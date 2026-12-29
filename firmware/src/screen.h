#ifndef OIL_LINK_SCREEN_H
#define OIL_LINK_SCREEN_H

#include <stdbool.h>
#include <stdint.h>

/* 128 × 64, eight pages in order, bit 0 at the top of each column.
 * The display driver handles the controller's column offset.
 * Values outside 0..100 tenths of a bar or -40..150 °C give dashes
 * and an empty bar for the affected row. */
void screen_draw(uint8_t pixels[1024], int bar_tenths, int celsius);

enum ScreenAlert { SCREEN_NONE, SCREEN_LOW, SCREEN_HOT, SCREEN_FAULT };

/* Apply one overlay after screen_draw. Bench alternative with bright edges. */
void screen_edges(uint8_t pixels[1024], enum ScreenAlert pressure,
                  enum ScreenAlert temperature, bool inverted);

/* Standard dashboard. Pulse the polarity of all 8,192 displayed pixels. */
void screen_alerts(uint8_t pixels[1024], enum ScreenAlert pressure,
                   enum ScreenAlert temperature, bool inverted);

/* Four small L marks. The longer horizontal stroke belongs at top left. */
void screen_corners(uint8_t pixels[1024]);

#endif
