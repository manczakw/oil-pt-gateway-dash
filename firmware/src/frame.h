#ifndef OIL_LINK_FRAME_H
#define OIL_LINK_FRAME_H

#include "monitor.h"

enum { FRAME_MS = 100 };

/* Check each acquisition, including those between periodic frames. */
static inline bool frame_due(const volatile View *previous, const View *next, uint32_t elapsed)
{
    return next->pressure != previous->pressure ||
           next->temperature != previous->temperature ||
           next->inverted != previous->inverted ||
           next->urgent || elapsed >= FRAME_MS;
}

#endif
