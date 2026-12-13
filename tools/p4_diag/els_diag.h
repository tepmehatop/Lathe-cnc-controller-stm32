#pragma once
#include <Arduino.h>

// Never wait for a USB monitor to connect. UART0 is free in this standalone test.
#define DIAG_LOG(...) do { Serial0.printf(__VA_ARGS__); Serial.printf(__VA_ARGS__); } while (0)
#define LCD_STAGE(msg) DIAG_LOG("[LCD] %s\n", msg)
