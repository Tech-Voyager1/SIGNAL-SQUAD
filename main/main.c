#include <stdio.h>
#include <string.h>

#include "freertos/FreeRTOS.h"
#include "freertos/task.h"

#include "esp_wifi.h"
#include "esp_event.h"
#include "esp_log.h"
#include "nvs_flash.h"
#include "esp_netif.h"
#include "esp_timer.h"


#define WIFI_SSID "ESP8266_TX"
#define WIFI_PASS "12345678"
#define WIFI_CHANNEL 1   //1 for esp8266

static const char *TAG = "ESP32_CSI_RX";

/* ================= CSI CALLBACK ================= */
// void csi_rx_cb(void *ctx, wifi_csi_info_t *info)
// {
//     if (!info || !info->buf) return;

//     printf("RSSI:%d LEN:%d CSI:",
//            info->rx_ctrl.rssi,
//            info->len);

//     for (int i = 0; i < info->len; i++) {
//         printf("%d,", info->buf[i]);
//     }
//     printf("\n");
// }

void csi_rx_cb(void *ctx, wifi_csi_info_t *info)
{
    static int64_t last_print_time = 0;
    int64_t now = esp_timer_get_time(); // microseconds

    if (now - last_print_time < 100000) {  // 100 ms
        return;
    }
    last_print_time = now;

    printf("RSSI:%d LEN:%d CSI:",
           info->rx_ctrl.rssi,
           info->len);

    for (int i = 0; i < info->len; i++) {
        printf("%d,", info->buf[i]);
    }
    printf("\n");
}

/* ================= WIFI EVENT HANDLER ================= */
static void wifi_event_handler(void *arg,
                               esp_event_base_t event_base,
                               int32_t event_id,
                               void *event_data)
{
    if (event_base == WIFI_EVENT &&
        event_id == WIFI_EVENT_STA_CONNECTED) {

        ESP_LOGI(TAG, "Connected to TX AP");

        /* CSI Configuration */
        wifi_csi_config_t csi_config = {
            .lltf_en = true,
            .htltf_en = true,
            .stbc_htltf2_en = false,
            .ltf_merge_en = true,
            .channel_filter_en = false,
            .manu_scale = false,
        };

        esp_wifi_set_csi_rx_cb(csi_rx_cb, NULL);
        esp_wifi_set_csi_config(&csi_config);
        esp_wifi_set_csi(true);

        ESP_LOGI(TAG, "CSI ENABLED");
    }
}

/* ================= WIFI INIT ================= */
void wifi_init(void)
{
    esp_netif_init();
    esp_event_loop_create_default();
    esp_netif_create_default_wifi_sta();

    wifi_init_config_t cfg = WIFI_INIT_CONFIG_DEFAULT();
    esp_wifi_init(&cfg);

    esp_event_handler_register(WIFI_EVENT,
                               ESP_EVENT_ANY_ID,
                               &wifi_event_handler,
                               NULL);

    wifi_config_t wifi_config = {
        .sta = {
            .ssid = WIFI_SSID,
            .password = WIFI_PASS,
            .threshold.authmode = WIFI_AUTH_WPA2_PSK,
        },
    };

    esp_wifi_set_mode(WIFI_MODE_STA);
    esp_wifi_set_config(WIFI_IF_STA, &wifi_config);

    esp_wifi_start();

    /* IMPORTANT: lock channel to TX */
    esp_wifi_set_channel(WIFI_CHANNEL, WIFI_SECOND_CHAN_NONE);
    

    /* Disable power saving for continuous CSI */
    esp_wifi_set_ps(WIFI_PS_NONE);

    esp_wifi_connect();
}

/* ================= MAIN ================= */
void app_main(void)
{
    nvs_flash_init();
    wifi_init();

    while (1) {
        vTaskDelay(pdMS_TO_TICKS(1000));
    }
}
