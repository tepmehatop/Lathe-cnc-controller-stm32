// Standalone bench test. No STM32 traffic, Wi-Fi, filesystem or LVGL.
// Both USB Serial/JTAG and UART0 (CH340) are used for the log.
#include <Arduino.h>
#include "esp_chip_info.h"
#include "els_diag.h"
#include "esp_lcd_panel_ops.h"

#if !P4_LCD_DIAG || CONFIG_ESP_REV_MIN_FULL < 300
#error "Use a production ESP32-P4 _v3_diag environment"
#endif

#if JC1060P470_DISPLAY && P7_PANEL_V2
#include "display_config_p7.h"
#include "jd9165_lcd.h"
#include "gt911_touch.h"
static jd9165_lcd lcd(P7_LCD_RST, P7_LCD_BL);
static gt911_touch touch(P7_TP_SDA, P7_TP_SCL, P7_TP_RST, P7_TP_INT);
constexpr int width = P7_LCD_H_RES, height = P7_LCD_V_RES;
#if P7_LCD_RST == 0
#define PANEL_NAME "jc1060p470_v3 GPIO0"
#elif P7_LCD_RST == 27
#define PANEL_NAME "jc1060p470iw_v3 GPIO27"
#else
#error "Unknown panel reset pin"
#endif
#elif JC8012P4A1C_DISPLAY && P4_NEW_PANEL
#include "display_config_p4.h"
#include "jd9365_lcd.h"
#include "gsl3680_touch.h"
static jd9365_lcd lcd(P4_LCD_RST);
static gsl3680_touch touch(P4_TP_SDA, P4_TP_SCL, P4_TP_RST, P4_TP_INT);
extern esp_lcd_panel_handle_t panel_handle;
constexpr int width = P4_LCD_H_RES, height = P4_LCD_V_RES;
#define PANEL_NAME "jc8012p4a1c_v3 GPIO27"
#else
#error "Unsupported V3 panel"
#endif

void setup() {
    Serial0.begin(115200);
    Serial.begin(115200);
    Serial.setTxTimeoutMs(30);
    delay(1200);
    esp_chip_info_t chip;
    esp_chip_info(&chip);
    DIAG_LOG("\n[ELS beta.3 DIAG " PANEL_NAME "] chip=%u reset=%d IDF=%s flash=%u psram=%u free=%u\n",
                   chip.revision, (int)esp_reset_reason(), esp_get_idf_version(),
                   ESP.getFlashChipSize(), ESP.getPsramSize(), ESP.getFreePsram());
    delay(500);
    lcd.begin();
    uint16_t *fb = lcd.frame_buffer();
    if (!fb) {
        while (true) {
            DIAG_LOG("[FAIL] no framebuffer\n");
            delay(2000);
        }
    }
    const uint16_t colors[] = {0xf800, 0x07e0, 0x001f, 0xffff};
    for (int y = 0; y < height; ++y) {
        for (int x = 0; x < width; ++x) {
            fb[y * width + x] = colors[y * 4 / height];
        }
    }
#if JC1060P470_DISPLAY
    lcd.lcd_draw_bitmap(0, 0, width, height, fb);
#else
    ESP_ERROR_CHECK(esp_lcd_panel_draw_bitmap(panel_handle, 0, 0, width, height, fb));
#endif
    DIAG_LOG("[LCD] RGBW submitted, waiting 3s before touch\n");
    delay(3000);
#if JC1060P470_DISPLAY
    DIAG_LOG("[TOUCH] GT911 start\n");
#else
    DIAG_LOG("[TOUCH] GSL3680 start\n");
#endif
    touch.begin();
    DIAG_LOG("[TOUCH] init returned, tap screen\n");
}

void loop() {
    static uint32_t last, count;
    static bool down;
    uint16_t x, y;
    bool pressed = touch.getTouch(&x, &y);
    if (pressed && !down) {
        ++count;
        DIAG_LOG("[TOUCH] x=%u y=%u\n", x, y);
    }
    down = pressed;
    if (millis() - last >= 2000) {
        last = millis();
        DIAG_LOG("[ELS beta.3 DIAG " PANEL_NAME "] alive ms=%lu taps=%lu\n", (unsigned long)last, (unsigned long)count);
    }
    delay(30);
}
