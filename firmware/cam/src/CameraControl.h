#pragma once
// Operator-only sensor settings; firmware/network maintenance auth is unchanged.
SemaphoreHandle_t cameraMutex;
esp_err_t cameraUnavailable(httpd_req_t *req,const char *message){httpd_resp_set_status(req,"503 Service Unavailable");httpd_resp_set_type(req,"text/plain");return httpd_resp_send(req,message,HTTPD_RESP_USE_STRLEN);}
bool cameraValue(JsonVariantConst v,int low,int high,int &out){if(!v.is<int>())return false;out=v.as<int>();return out>=low&&out<=high;}
esp_err_t cameraSettingsHandler(httpd_req_t *req){
  if(!cameraReady||otaUpdating)return cameraUnavailable(req,"Camera unavailable");
  StaticJsonDocument<1536> input;
  if(req->method==HTTP_POST){
    if(!req->content_len||req->content_len>768)return httpd_resp_send_err(req,HTTPD_400_BAD_REQUEST,"Camera settings body too large");
    char body[769]={};size_t got=0;while(got<req->content_len){int n=httpd_req_recv(req,body+got,req->content_len-got);if(n<=0)return ESP_FAIL;got+=n;}
    if(deserializeJson(input,body)||!input.is<JsonObject>())return httpd_resp_send_err(req,HTTPD_400_BAD_REQUEST,"Invalid camera JSON object");
    int v;for(auto name:{"vflip","hmirror","maxFps"})if(!input[name].isNull()){
      if(!cameraValue(input[name],!strcmp(name,"maxFps")?1:0,!strcmp(name,"maxFps")?30:1,v))return httpd_resp_send_err(req,HTTPD_400_BAD_REQUEST,"Camera setting outside supported range");
    }
    for(const auto &t:cameraTunings)if(!input[t.name].isNull()&&!cameraValue(input[t.name],t.low,t.high,v))
      return httpd_resp_send_err(req,HTTPD_400_BAD_REQUEST,"Camera setting outside supported range");
    if(!input["resolution"].isNull()){
      const char *r=input["resolution"]|"";
      if(!cameraSizeAllowed(cameraSizeFrom(r)))return httpd_resp_send_err(req,HTTPD_400_BAD_REQUEST,"Resolution not supported; GET /api/camera lists them");
    }
  }
  if(xSemaphoreTake(cameraMutex,pdMS_TO_TICKS(300))!=pdTRUE)return cameraUnavailable(req,"Camera busy");
  sensor_t *s=esp_camera_sensor_get();int failed=0;
  if(s&&req->method==HTTP_POST){
    if(!input["resolution"].isNull()){const framesize_t f=framesize_t(cameraSizeFrom(input["resolution"]|""));failed|=s->set_framesize(s,f);
      if(!failed){nvs_handle_t nvs;if(nvs_open("masthead",NVS_READWRITE,&nvs)==ESP_OK){nvs_set_u8(nvs,"framesize",uint8_t(f));nvs_commit(nvs);nvs_close(nvs);}}}
    {nvs_handle_t nvs;const bool saving=nvs_open("masthead",NVS_READWRITE,&nvs)==ESP_OK;
     for(const auto &t:cameraTunings)if(!input[t.name].isNull()){const int x=input[t.name].as<int>();const int r=t.set(s,x);failed|=r;
       if(!r&&saving)nvs_set_i16(nvs,t.key,int16_t(x));}
     if(saving){nvs_commit(nvs);nvs_close(nvs);}}
    if(!input["vflip"].isNull())failed|=s->set_vflip(s,input["vflip"].as<int>());
    if(!input["hmirror"].isNull())failed|=s->set_hmirror(s,input["hmirror"].as<int>());
    // Keep the mount orientation across camera restarts.
    if(!failed&&(!input["vflip"].isNull()||!input["hmirror"].isNull())){nvs_handle_t nvs;
      if(nvs_open("masthead",NVS_READWRITE,&nvs)==ESP_OK){nvs_set_u8(nvs,"vflip",s->status.vflip?1:0);nvs_set_u8(nvs,"hmirror",s->status.hmirror?1:0);nvs_commit(nvs);nvs_close(nvs);}}
    if(!input["maxFps"].isNull()){streamMaxFps=uint8_t(input["maxFps"].as<int>());nvs_handle_t nvs;
      if(nvs_open("masthead",NVS_READWRITE,&nvs)==ESP_OK){nvs_set_u8(nvs,"maxfps",streamMaxFps);nvs_commit(nvs);nvs_close(nvs);}}
  }
  StaticJsonDocument<2048> d;
  if(s){const auto &v=s->status;d["resolution"]=cameraSizeName(v.framesize);
    d["width"]=resolution[v.framesize].width;d["height"]=resolution[v.framesize].height;
    const camera_sensor_info_t *info=esp_camera_sensor_get_info(&s->id);d["sensor"]=info?info->name:"unknown";
    d["maxResolution"]=cameraSizeName(cameraMaxSize);d["maxFps"]=streamMaxFps.load();d["viewers"]=videostream::viewers.load();
    auto sizes=d.createNestedArray("resolutions");for(const auto &c:cameraSizes)if(c.size<=cameraMaxSize)sizes.add(c.name);
    d["vflip"]=v.vflip;d["hmirror"]=v.hmirror;for(const auto &t:cameraTunings)d[t.name]=t.get(v);}
  xSemaphoreGive(cameraMutex);
  if(!s||failed)return httpd_resp_send_err(req,HTTPD_500_INTERNAL_SERVER_ERROR,"Camera rejected settings; read current values");
  String out;serializeJson(d,out);httpd_resp_set_type(req,"application/json");httpd_resp_set_hdr(req,"Cache-Control","no-store");return httpd_resp_send(req,out.c_str(),out.length());
}
