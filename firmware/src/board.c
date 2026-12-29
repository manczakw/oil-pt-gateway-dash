#include "board.h"

static volatile uint32_t ticks;
static volatile bool panel_tripped;
static volatile bool sensor_tripped;

bool take_sensor_fault(void)
{
    /* Consume PA1 once per acquisition without losing a concurrent tick. */
    uint32_t mask = __get_PRIMASK();
    __disable_irq();
    bool tripped = sensor_tripped;
    sensor_tripped = false;
    __set_PRIMASK(mask);
    return tripped;
}

bool panel_fault(void)
{
    /* Preserve PA8 lows seen during ramp, between scans or mid-transfer. */
    if (!(GPIOA->IDR & (1u << PA_PANEL_FAULT)))
        panel_tripped = true;
    return panel_tripped;
}

void SysTick_Handler(void)
{
    ++ticks;
    if (!(GPIOA->IDR & (1u << PA_SENSOR_FAULT)))
        sensor_tripped = true;
    if (PANEL_MODE != PANEL_OFF)
        (void)panel_fault();
}

uint32_t millis(void)
{
    return ticks;
}

void delay_ms(uint32_t duration)
{
    uint32_t start = millis();
    /* Include a full tick even when entering just before a tick boundary. */
    while (millis() - start <= duration)
        __WFI();
}

static bool wait_bits(volatile uint32_t *reg, uint32_t mask, uint32_t expected)
{
    uint32_t start = millis();
    while ((*reg & mask) != expected)
        if (millis() - start >= 5)
            return false;
    return true;
}

static void output(GPIO_TypeDef *port, unsigned pin, bool high)
{
    drive(port, pin, high);
    port->OTYPER &= ~(1u << pin);
    port->OSPEEDR &= ~(3u << (pin * 2u));
    pin_mode(port, pin, OUTPUT);
}

void board_init(void)
{
    /* Reset clock tree is HSI16, no PLL or external crystal. */
    RCC->IOPENR |= RCC_IOPENR_GPIOAEN | RCC_IOPENR_GPIOBEN | RCC_IOPENR_GPIOCEN;
    (void)RCC->IOPENR;
    output(GPIOB, PB_ANALOG_EN, false);
    output(GPIOB, PB_DBG, false);

    /* R52 pulls ON high during reset. Hold the glass in reset and take
     * all signal lines low before taking ownership of its power switch. */
    output(GPIOC, PC_RESET, false);
    output(GPIOA, PA_CS, false);
    output(GPIOA, PA_SCK, false);
    output(GPIOA, PA_MOSI, false);
    output(GPIOB, PB_DC, false);
    output(GPIOA, PA_PANEL_EN, PANEL_MODE != PANEL_OFF);

    pin_mode(GPIOA, PA_SENSOR_FAULT, INPUT);
    pin_mode(GPIOA, PA_PANEL_FAULT, INPUT);
    pin_mode(GPIOA, PA_PRESS, ANALOG);
    pin_mode(GPIOA, PA_NTC, ANALOG);
    pin_mode(GPIOA, PA_EXC, ANALOG);
    pin_mode(GPIOB, PB_INPUT, ANALOG);

    RCC->APBENR1 |= RCC_APBENR1_DBGEN;
    (void)RCC->APBENR1;
    DBG->APBFZ1 |= DBG_APB_FZ1_DBG_IWDG_STOP; /* Freeze only on debugger halt */
    SCB->VTOR = FLASH_BASE;
    SysTick_Config(16000u);
}

bool watchdog_start(void)
{
    IWDG->KR = 0xcccc; /* Start, including LSI */
    IWDG->KR = 0x5555; /* Allow configuration */
    IWDG->PR = 3;      /* LSI / 32 */
    IWDG->RLR = 499;   /* Nominal 500 ms */
    if (!wait_bits(&IWDG->SR, IWDG_SR_PVU | IWDG_SR_RVU, 0))
        return false;
    IWDG->KR = 0xaaaa;
    return true;
}

bool adc_init(void)
{
    RCC->APBENR2 |= RCC_APBENR2_ADCEN;
    (void)RCC->APBENR2;
    /* ES0487 section 2.5. Configure both CFGRs with ADEN clear. */
    ADC1->CFGR1 = 0; /* 12-bit, software start, one selected channel */
    /* RM0444 15.4.6. Settling and the 20 ms scan interval both exceed
     * tIDLE (100 us). Rearm on each trigger, keeping PCLK / 2. */
    ADC1->CFGR2 = ADC_CFGR2_CKMODE_0 | ADC_CFGR2_LFTRIG;
    ADC1->SMPR = ADC_SMPR_SMP1; /* All channels use 160.5 cycles */
    ADC1_COMMON->CCR |= ADC_CCR_VREFEN;
    ADC1->CR = ADC_CR_ADVREGEN;
    delay_ms(1); /* Exceeds both 20 us regulator and 12 us VREFINT startup */

    /* RM0444 section 15.3.3. CALFACT reports one less than the correction. */
    unsigned sum = 0;
    for (unsigned i = 0; i < 8; ++i) {
        ADC1->CR = ADC_CR_ADVREGEN | ADC_CR_ADCAL;
        if (!wait_bits(&ADC1->CR, ADC_CR_ADCAL, 0))
            return false;
        sum += (ADC1->CALFACT & ADC_CALFACT_CALFACT) + 1u;
    }
    unsigned factor = (sum + 4u) / 8u;
    delay_ms(1);
    ADC1->ISR = ADC_ISR_ADRDY | ADC_ISR_EOC | ADC_ISR_EOS | ADC_ISR_OVR;
    ADC1->CR = ADC_CR_ADVREGEN | ADC_CR_ADEN;
    if (!wait_bits(&ADC1->ISR, ADC_ISR_ADRDY, ADC_ISR_ADRDY))
        return false;
    ADC1->CALFACT = factor > 127 ? 127 : factor;
    return true;
}

static bool convert(uint32_t channel, uint16_t *value)
{
    if (!wait_bits(&ADC1->CR, ADC_CR_ADSTART, 0))
        return false;
    ADC1->ISR = ADC_ISR_CCRDY | ADC_ISR_EOC | ADC_ISR_EOS | ADC_ISR_OVR;
    ADC1->CHSELR = channel;
    if (!wait_bits(&ADC1->ISR, ADC_ISR_CCRDY, ADC_ISR_CCRDY))
        return false;
    ADC1->ISR = ADC_ISR_CCRDY;
    ADC1->CR = ADC_CR_ADVREGEN | ADC_CR_ADSTART;
    if (!wait_bits(&ADC1->ISR, ADC_ISR_EOC, ADC_ISR_EOC))
        return false;
    *value = (uint16_t)ADC1->DR;
    return !(ADC1->ISR & ADC_ISR_OVR);
}

bool adc_sample(Sample *sample)
{
    sample->ms = millis();
    uint32_t flags = GPIOA->IDR;
    /* No SPI or LED activity. Pair pressure with its excitation first. */
    if (!convert(ADC_CHSELR_CHSEL0, &sample->pressure) ||
        !convert(ADC_CHSELR_CHSEL6, &sample->excitation) ||
        !convert(ADC_CHSELR_CHSEL2, &sample->ntc) ||
        !convert(ADC_CHSELR_CHSEL11, &sample->input) ||
        !convert(ADC_CHSELR_CHSEL13, &sample->vref))
        return false;
    flags &= GPIOA->IDR; /* Active low at either edge invalidates this frame */
    sample->sensor_fault = take_sensor_fault() || !(flags & (1u << PA_SENSOR_FAULT));
    sample->display_fault = !(flags & (1u << PA_PANEL_FAULT));
    return true;
}
