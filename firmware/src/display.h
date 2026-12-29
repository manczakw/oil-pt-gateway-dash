#ifndef OIL_LINK_DISPLAY_H
#define OIL_LINK_DISPLAY_H

#include "monitor.h"

bool display_start(void);
bool display_update(const View *view);
void display_stop(void);
#endif
