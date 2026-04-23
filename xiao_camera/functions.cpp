#include "esp_http_server.h"
#include "esp_timer.h"
#include "esp_camera.h"
#include "img_converters.h"
#include "fb_gfx.h"
#include "esp32-hal-ledc.h"
#include "sdkconfig.h"
#include "HardwareSerial.h"

#define PART_BOUNDARY "123456789000000000000987654321"

static const char *CONTENT_TYPE = "multipart/x-mixed-replace;boundary=" PART_BOUNDARY;
static const char *STREAM_BOUNDARY = "\r\n--" PART_BOUNDARY "\r\n";
static const char *STREAM_PART = "Content-Type: image/jpeg\r\nContent-Length: %u\r\nX-Timestamp: %d.%06d\r\n\r\n";

using timestamp_t = struct timeval;
httpd_handle_t stream_httpd = NULL;


void get_timestamp(timestamp_t *timestamp, camera_fb_t *fb){
    timestamp->tv_sec = fb->timestamp.tv_sec;
    timestamp->tv_usec = fb->timestamp.tv_usec;
}



static esp_err_t stream_handler(httpd_req_t *req){
  camera_fb_t *fb = NULL;
  timestamp_t timestamp;
  esp_err_t res = ESP_OK;
  size_t hlen;
  size_t frame_len = 0;
  uint8_t *frame = NULL;
  
  char *buffer[128];

  res = httpd_resp_set_type(req, CONTENT_TYPE);
  res = httpd_resp_set_hdr(req, "Access-Control-Allow-Origin", "*");
  res = httpd_resp_set_hdr(req, "X-Framerate", "60");

  if(res != ESP_OK) return res;

  for(;;){
    fb = esp_camera_fb_get();
    if (!fb) return ESP_FAIL;

    get_timestamp(&timestamp, fb);
    frame_len = fb->len;
    frame = fb->buf;

    if (res == ESP_OK){
      hlen = snprintf((char *)buffer, 128, STREAM_PART, frame_len, timestamp.tv_sec, timestamp.tv_usec);
      res = httpd_resp_send_chunk(req, STREAM_BOUNDARY, strlen(STREAM_BOUNDARY));
      res = httpd_resp_send_chunk(req, (const char *)buffer, hlen);
      res = httpd_resp_send_chunk(req, (const char *)frame, frame_len);
    }
    
    if (fb){
      esp_camera_fb_return(fb);
      frame = NULL;
      fb = NULL;
    } else if(frame){
      free(frame);
    }

    if (res != ESP_OK) return res;
  }
}


int start_camera_web_service(){
  httpd_config_t config = HTTPD_DEFAULT_CONFIG();
  config.max_uri_handlers = 16;

  httpd_uri_t stream_uri = {
    .uri = "/",
    .method = HTTP_GET,
    .handler = stream_handler,
    .user_ctx = NULL,
    .is_websocket = true,
    .handle_ws_control_frames = false,
    .supported_subprotocol = NULL
  };

  if (httpd_start(&stream_httpd, &config) != ESP_OK) return -1;
  httpd_register_uri_handler(stream_httpd, &stream_uri);
  return config.server_port;
}


