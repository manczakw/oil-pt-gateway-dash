#include "screen.h"

/* Units, dash and icons from enclosure/oled_preview.py.
 * Each glyph row has its left pixel in bit 4. */
enum { LETTER_B, LETTER_A, LETTER_R, DEGREE, LETTER_C, DASH };
static const uint8_t font[][7] = {
    [LETTER_B] = {16, 16, 30, 17, 17, 17, 30},
    [LETTER_A] = { 0,  0, 14,  1, 15, 17, 15},
    [LETTER_R] = { 0,  0, 22, 25, 16, 16, 16},
    [DEGREE]   = { 4, 10,  4,  0,  0,  0,  0},
    [LETTER_C] = {14, 17, 16, 16, 16, 17, 14},
    [DASH]     = { 0,  0,  0, 31,  0,  0,  0},
};

/* Columns 3 through 25, bit 0 at the top of each 32-pixel row. */
static const uint32_t icons[2][23] = {
    {0x03000, 0x04800, 0x08800, 0x11000, 0x7e000, 0x42000, 0x42000, 0x42400,
     0x42400, 0x43c00, 0x42400, 0x42400, 0x42000, 0x42000, 0x42000, 0x22000,
     0x19000, 0x05000, 0x02800, 0x01800, 0x31800, 0x7c800, 0x30000},
    {0x03000, 0x04800, 0x08800, 0x11000, 0x7e000, 0x42000, 0x42000, 0x40000,
     0x4fff8, 0x4e008, 0x4fff8, 0x40920, 0x42920, 0x42000, 0x42000, 0x22000,
     0x19000, 0x05000, 0x02800, 0x01800, 0x31800, 0x7c800, 0x30000},
};

static void clear(uint8_t *pixels)
{
    for (unsigned i = 0; i < 1024; ++i)
        pixels[i] = 0;
}

static void fill(uint8_t *pixels, unsigned x, unsigned y, unsigned w, unsigned h)
{
    for (unsigned row = y; row < y + h; ++row) {
        uint8_t *page = pixels + 128 * (row / 8);
        for (unsigned col = x; col < x + w; ++col)
            page[col] |= (uint8_t)(1u << (row % 8));
    }
}

static void glyph(uint8_t *pixels, unsigned x, unsigned y, unsigned index, unsigned size)
{
    for (unsigned row = 0; row < 7; ++row)
        for (unsigned col = 0; col < 5; ++col)
            if (font[index][row] & (16u >> col))
                fill(pixels, x + col * size, y + row * size, size, size);
}

/* Original 12 × 20 numerals, three-pixel stems. Most significant bit
 * of each 12-bit row is at the left. Keep the 0 and 8 counters open. */
static const uint16_t figures[10][20] = {
    {0x3fc,0x7fe,0xfff,0xe07,0xe07, 0xe07,0xe07,0xe07,0xe07,0xe07,
     0xe07,0xe07,0xe07,0xe07,0xe07, 0xe07,0xe07,0xfff,0x7fe,0x3fc},
    {0x038,0x078,0x0f8,0x1f8,0x3f8, 0x3b8,0x338,0x038,0x038,0x038,
     0x038,0x038,0x038,0x038,0x038, 0x038,0x038,0x3fe,0x3fe,0x3fe},
    {0x3fc,0x7fe,0xfff,0xe07,0xe07, 0x007,0x007,0x00f,0x01e,0x03c,
     0x078,0x0f0,0x1e0,0x3c0,0x780, 0xf00,0xe00,0xfff,0xfff,0xfff},
    {0x3fc,0x7fe,0xfff,0xe07,0xe07, 0x007,0x007,0x00f,0x1fe,0x1fc,
     0x1fe,0x00f,0x007,0x007,0x007, 0xe07,0xe07,0xfff,0x7fe,0x3fc},
    {0x01c,0x03c,0x07c,0x07c,0x0fc, 0x0fc,0x1dc,0x1dc,0x39c,0x39c,
     0x71c,0x71c,0xe1c,0xfff,0xfff, 0xfff,0x01c,0x01c,0x01c,0x01c},
    {0xfff,0xfff,0xfff,0xe00,0xe00, 0xe00,0xe00,0xe00,0xffc,0xffe,
     0xfff,0x007,0x007,0x007,0x007, 0xe07,0xe07,0xfff,0x7fe,0x3fc},
    {0x3fc,0x7fe,0xfff,0xe07,0xe07, 0xe00,0xe00,0xe00,0xffc,0xffe,
     0xfff,0xe07,0xe07,0xe07,0xe07, 0xe07,0xe07,0xfff,0x7fe,0x3fc},
    {0xfff,0xfff,0xfff,0x007,0x00f, 0x00e,0x01e,0x01c,0x03c,0x038,
     0x078,0x070,0x0f0,0x0e0,0x0e0, 0x1e0,0x1c0,0x1c0,0x1c0,0x1c0},
    {0x3fc,0x7fe,0xfff,0xe07,0xe07, 0xe07,0xe07,0xf0f,0x7fe,0x3fc,
     0x7fe,0xf0f,0xe07,0xe07,0xe07, 0xe07,0xe07,0xfff,0x7fe,0x3fc},
    {0x3fc,0x7fe,0xfff,0xe07,0xe07, 0xe07,0xe07,0xe07,0xe07,0xfff,
     0x7ff,0x3ff,0x007,0x007,0x007, 0xe07,0xe07,0xfff,0x7fe,0x3fc}
};

static void digit(uint8_t *pixels, unsigned x, unsigned n)
{
    for (unsigned i = 0; i < 20; ++i) {
        unsigned y = 1 + i;
        for (unsigned j = 0; j < 12; ++j)
            if (figures[n][i] & (0x800u >> j))
                pixels[y / 8 * 128 + x + j] |= 1u << (y % 8);
    }
}

static void invalid(uint8_t *pixels, unsigned y)
{
    glyph(pixels, 81, y, DASH, 2);
    glyph(pixels, 93, y, DASH, 2);
}

static void bar(uint8_t *pixels, unsigned y, unsigned width)
{
    fill(pixels, 2, y, 124, 1);
    fill(pixels, 2, y + 5, 124, 1);
    fill(pixels, 2, y + 1, 1, 4);
    fill(pixels, 125, y + 1, 1, 4);
    fill(pixels, 4, y + 2, width, 2);
}

void screen_draw(uint8_t pixels[1024], int bar_tenths, int celsius)
{
    clear(pixels);
    for (unsigned row = 0; row < 2; ++row)
        for (unsigned col = 0; col < 23; ++col)
            for (unsigned page = 0; page < 3; ++page)
                pixels[row * 512 + page * 128 + 3 + col] =
                    (uint8_t)(icons[row][col] >> (8 * page));

    glyph(pixels, 109, 10, LETTER_B, 1);
    glyph(pixels, 115, 10, LETTER_A, 1);
    glyph(pixels, 121, 10, LETTER_R, 1);
    glyph(pixels, 109, 42, DEGREE, 1);
    glyph(pixels, 115, 42, LETTER_C, 1);

    /* The preview's 0..6 bar and 20..150 °C scales affect fill only. */
    unsigned pressure_width = 0;
    if (bar_tenths >= 0 && bar_tenths <= 100) {
        digit(pixels, 95, bar_tenths % 10);
        fill(pixels, 90, 18, 3, 3);
        digit(pixels, 76, bar_tenths / 10 % 10);
        if (bar_tenths == 100)
            digit(pixels, 62, 1);
        pressure_width = bar_tenths < 60 ? 2u * (unsigned)bar_tenths : 120u;
    } else {
        invalid(pixels, 4);
    }
    bar(pixels, 23, pressure_width);

    unsigned temperature_width = 0;
    if (celsius >= -40 && celsius <= 150) {
        unsigned value = celsius < 0 ? -celsius : celsius;
        unsigned x = 95;
        do {
            digit(pixels + 512, x, value % 10);
            value /= 10;
            x -= 14;
        } while (value);
        if (celsius < 0)
            fill(pixels, x + 1, 42, 10, 3);
        if (celsius > 20)
            temperature_width = (120u * (unsigned)(celsius - 20) + 65) / 130;
    } else {
        invalid(pixels, 36);
    }
    bar(pixels, 55, temperature_width);
}

/* Bold 7 × 10 capitals. The left pixel of each row is in bit 6. */
enum { CAP_L, CAP_O, CAP_W, CAP_H, CAP_T, CAP_E, CAP_R };
static const uint8_t capitals[][10] = {
    [CAP_L] = {0x60, 0x60, 0x60, 0x60, 0x60, 0x60, 0x60, 0x60, 0x7f, 0x7f},
    [CAP_O] = {0x3e, 0x7f, 0x63, 0x63, 0x63, 0x63, 0x63, 0x63, 0x7f, 0x3e},
    [CAP_W] = {0x63, 0x63, 0x63, 0x63, 0x6b, 0x6b, 0x6b, 0x7f, 0x3e, 0x36},
    [CAP_H] = {0x63, 0x63, 0x63, 0x63, 0x7f, 0x7f, 0x63, 0x63, 0x63, 0x63},
    [CAP_T] = {0x7f, 0x7f, 0x1c, 0x1c, 0x1c, 0x1c, 0x1c, 0x1c, 0x1c, 0x1c},
    [CAP_E] = {0x7f, 0x7f, 0x60, 0x60, 0x7e, 0x7e, 0x60, 0x60, 0x7f, 0x7f},
    [CAP_R] = {0x7e, 0x7f, 0x63, 0x63, 0x7f, 0x7e, 0x6c, 0x66, 0x63, 0x63},
};

static void badge(uint8_t *pixels, enum ScreenAlert alert, bool inverted)
{
    static const uint8_t words[][3] = {
        [SCREEN_LOW]   = {CAP_L, CAP_O, CAP_W},
        [SCREEN_HOT]   = {CAP_H, CAP_O, CAP_T},
        [SCREEN_FAULT] = {CAP_E, CAP_R, CAP_R},
    };
    if (alert < SCREEN_LOW || alert > SCREEN_FAULT)
        return;

    /* A 32 × 16 outline with clipped corners, exclamation mark and label.
     * The surrounding oil can ends at x=25 and 10.0 starts at x=62. */
    fill(pixels, 31, 3, 28, 1);
    fill(pixels, 31, 18, 28, 1);
    fill(pixels, 29, 5, 1, 12);
    fill(pixels, 60, 5, 1, 12);
    fill(pixels, 30, 4, 1, 1);
    fill(pixels, 59, 4, 1, 1);
    fill(pixels, 30, 17, 1, 1);
    fill(pixels, 59, 17, 1, 1);
    fill(pixels, 31, 6, 3, 6);
    fill(pixels, 31, 14, 3, 2);
    for (unsigned i = 0; i < 3; ++i) {
        const uint8_t *letter = capitals[words[alert][i]];
        for (unsigned row = 0; row < 10; ++row)
            for (unsigned col = 0; col < 7; ++col)
                if (letter[row] & (64u >> col))
                    fill(pixels, 36 + i * 8 + col, 6 + row, 1, 1);
    }

    if (inverted) {
        /* Flip only the badge, skipping its rounded corners. */
        for (unsigned x = 29; x <= 60; ++x) {
            unsigned inset = (x == 29 || x == 60) ? 2u : (x == 30 || x == 59);
            pixels[x] ^= (uint8_t)(0xf8u << inset);
            pixels[x + 128] ^= 0xff;
            pixels[x + 256] ^= (uint8_t)(0x07u >> inset);
        }
    }
}

void screen_edges(uint8_t pixels[1024], enum ScreenAlert pressure,
                  enum ScreenAlert temperature, bool inverted)
{
    badge(pixels, pressure, inverted);
    badge(pixels + 512, temperature, inverted);
    if (inverted && (pressure || temperature)) {
        /* Leave a clear gap above the 20-pixel numerals. */
        fill(pixels, 0, 0, 2, 64);
        fill(pixels, 126, 0, 2, 64);
        fill(pixels, 0, 0, 26, 2);
        fill(pixels, 108, 0, 20, 2);
        fill(pixels, 0, 61, 128, 3);
    }
}

void screen_alerts(uint8_t pixels[1024], enum ScreenAlert pressure,
                   enum ScreenAlert temperature, bool inverted)
{
    /* Complement the entire visible image once. No latched controller
     * mode, power cycling, blank frame or second framebuffer on U4. */
    badge(pixels, pressure, false);
    badge(pixels + 512, temperature, false);
    if (inverted && (pressure || temperature))
        for (unsigned i = 0; i < 1024; ++i)
            pixels[i] ^= 0xff;
}

void screen_corners(uint8_t pixels[1024])
{
    clear(pixels);
    fill(pixels, 0, 0, 9, 1);
    fill(pixels, 0, 63, 5, 1);
    fill(pixels, 123, 0, 5, 1);
    fill(pixels, 123, 63, 5, 1);
    fill(pixels, 0, 0, 1, 5);
    fill(pixels, 0, 59, 1, 5);
    fill(pixels, 127, 0, 1, 5);
    fill(pixels, 127, 59, 1, 5);
}
