#include "board.h"
#include "display.h"

static uint8_t pixels[1024];

static bool idle(void)
{
    /* TXE alone can be high with bytes still queued. ES0487 section 2.12. */
    uint32_t start = millis();
    while ((SPI1->SR & (SPI_SR_TXE | SPI_SR_FTLVL | SPI_SR_BSY)) != SPI_SR_TXE)
        if (millis() - start >= 3)
            return false;
    return !(SPI1->SR & SPI_SR_MODF);
}

static bool send(bool data, const uint8_t *bytes, unsigned count)
{
    uint32_t start = millis();
    drive(GPIOB, PB_DC, data);
    drive(GPIOA, PA_CS, false);
    for (unsigned i = 0; i < count; ++i) {
        while (!(SPI1->SR & SPI_SR_TXE))
            if (millis() - start >= 3)
                return false;
        if (panel_fault() || (SPI1->SR & SPI_SR_MODF))
            return false;
        /* An 8-bit store prevents accidental packing of a second byte. */
        *(volatile uint8_t *)&SPI1->DR = bytes[i];
    }
    if (!idle())
        return false;
    drive(GPIOA, PA_CS, true);
    return !panel_fault();
}

static bool write_frame(bool blank)
{
    for (unsigned page = 0; page < 8; ++page) {
        /* Blank all 132 RAM columns regardless of the visible offset.
         * The buffer is zero-initialized until the first drawing call. */
        const uint8_t addr[] = { (uint8_t)(0xb0 | page), 0x10, blank ? 0x00 : 0x04 };
        if (!send(false, addr, sizeof addr) ||
            !send(true, blank ? pixels : &pixels[128 * page], blank ? 132 : 128))
            return false;
    }
    return true;
}

bool display_start(void)
{
    /* Caller kept PC6 low through the initial supply settling interval.
     * PA6 stays analog. SPI1 uses AF0, mode 0, MSB first, 1 MHz, TX only. */
    if (panel_fault())
        return false;
    drive(GPIOA, PA_CS, true);
    RCC->APBENR2 |= RCC_APBENR2_SPI1EN;
    (void)RCC->APBENR2;
    SPI1->CR1 = SPI_CR1_MSTR | SPI_CR1_SSM | SPI_CR1_SSI |
                SPI_CR1_BIDIMODE | SPI_CR1_BIDIOE | SPI_CR1_BR_1 | SPI_CR1_BR_0;
    SPI1->CR2 = SPI_CR2_DS_2 | SPI_CR2_DS_1 | SPI_CR2_DS_0;
    GPIOA->AFR[0] &= ~((15u << (4 * PA_SCK)) | (15u << (4 * PA_MOSI)));
    pin_mode(GPIOA, PA_SCK, ALTERNATE);
    pin_mode(GPIOA, PA_MOSI, ALTERNATE);
    SPI1->CR1 |= SPI_CR1_SPE;
    if (panel_fault())
        return false;
    drive(GPIOC, PC_RESET, true);
    delay_ms(10);

    /* Raystar REA012864AEWAP3N0, section 6.2. Hold display off while
     * clearing GDDRAM, start at low contrast pending current measurements. */
    static const uint8_t setup[] = {
        0xae, 0xd5, 0xf0, 0xa8, 0x3f, 0xd3, 0x00, 0x40, 0xad, 0x8a,
        0xa1, 0xc8, 0xda, 0x12, 0x81, 0x08, 0xd9, 0x22, 0xdb, 0x20, 0xa4, 0xa6
    };
    const uint8_t on = 0xaf;
    /* pixels is zero-initialized once per boot. Never retry a failed panel. */
    if (!send(false, setup, sizeof setup) || !write_frame(true) || !send(false, &on, 1))
        return false;
    if (PANEL_MODE == PANEL_CORNERS) {
        screen_corners(pixels);
        return write_frame(false);
    }
    return true;
}

bool display_update(const View *view)
{
    screen_draw(pixels, view->bar_tenths, view->celsius);
#ifdef EDGE_PULSE
    screen_edges(pixels, view->pressure, view->temperature, view->inverted);
#else
    screen_alerts(pixels, view->pressure, view->temperature, view->inverted);
#endif
    return write_frame(false);
}

void display_stop(void)
{
    if (RCC->APBENR2 & RCC_APBENR2_SPI1EN) {
        if (idle()) {
            SPI1->CR1 &= ~SPI_CR1_SPE;
        } else {
            /* A wedged peripheral must not block acquisition or drive J3. */
            drive(GPIOC, PC_RESET, false);
            RCC->APBRSTR2 |= RCC_APBRSTR2_SPI1RST;
            RCC->APBRSTR2 &= ~RCC_APBRSTR2_SPI1RST;
        }
    }
    drive(GPIOC, PC_RESET, false);
    drive(GPIOA, PA_CS, false);
    drive(GPIOB, PB_DC, false);
    drive(GPIOA, PA_SCK, false);
    drive(GPIOA, PA_MOSI, false);
    pin_mode(GPIOA, PA_SCK, OUTPUT);
    pin_mode(GPIOA, PA_MOSI, OUTPUT);
    drive(GPIOA, PA_PANEL_EN, false);
    RCC->APBENR2 &= ~RCC_APBENR2_SPI1EN;
}
