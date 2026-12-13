// Standalone bench test. No STM32 traffic, Wi-Fi, filesystem or LVGL.
// ROM output goes to UART0 on the CH340-equipped 10153001-V3.
#include <Arduino.h>
#include "esp_chip_info.h"
#include "esp_rom_sys.h"
#include "esp_lcd_panel_ops.h"
#include "display_config_p4.h"
#include "jd9365_lcd.h"
#include "gsl3680_touch.h"

#if !P4_NEW_PANEL || !P4_LCD_DIAG || CONFIG_ESP_REV_MIN_FULL < 300
#error "Build with jc8012p4a1c_v3_diag (production ESP32-P4)"
#endif

static jd9365_lcd lcd(P4_LCD_RST);
static gsl3680_touch touch(P4_TP_SDA, P4_TP_SCL, P4_TP_RST, P4_TP_INT);
extern esp_lcd_panel_handle_t panel_handle;

void setup() {
    esp_chip_info_t chip;
    esp_chip_info(&chip);
    esp_rom_printf("\n[ELS V3 TEST 1] chip=%u reset=%d IDF=%s flash=%u psram=%u free=%u\n",
                   chip.revision, (int)esp_reset_reason(), esp_get_idf_version(),
                   ESP.getFlashChipSize(), ESP.getPsramSize(), ESP.getFreePsram());
    delay(500);
    lcd.begin();
    uint16_t *fb = lcd.frame_buffer();
    if (!fb) {
        while (true) {
            esp_rom_printf("[FAIL] no framebuffer\n");
            delay(2000);
        }
    }
    const uint16_t colors[] = {0xf800, 0x07e0, 0x001f, 0xffff};
    for (int y = 0; y < P4_LCD_V_RES; ++y) {
        for (int x = 0; x < P4_LCD_H_RES; ++x) {
            fb[y * P4_LCD_H_RES + x] = colors[y * 4 / P4_LCD_V_RES];
        }
    }
    ESP_ERROR_CHECK(esp_lcd_panel_draw_bitmap(panel_handle, 0, 0, P4_LCD_H_RES, P4_LCD_V_RES, fb));
    esp_rom_printf("[LCD] RGBW submitted, waiting 3s before touch\n");
    delay(3000);
    esp_rom_printf("[TOUCH] GSL3680 start\n");
    touch.begin();
    esp_rom_printf("[TOUCH] init returned, tap screen\n");
}

void loop() {
    static uint32_t last, count;
    static bool down;
    uint16_t x, y;
    bool pressed = touch.getTouch(&x, &y);
    if (pressed && !down) {
        ++count;
        esp_rom_printf("[TOUCH] x=%u y=%u\n", x, y);
    }
    down = pressed;
    if (millis() - last >= 2000) {
        last = millis();
        esp_rom_printf("[ELS V3 TEST 1] alive ms=%lu taps=%lu\n", (unsigned long)last, (unsigned long)count);
    }
    delay(30);
}
