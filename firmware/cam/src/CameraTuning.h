#pragma once
// 1.4.7: image controls the operator can set from /api/camera. Each is saved in NVS
// "masthead" under its key and reapplied at boot, so a tuned picture survives restarts.
// Before 1.4.7 the OV3660 ran on its power-on defaults and only brightness/exposure
// could be changed (and were not saved).
struct CameraTuning {
  const char *name,*key;int low,high;
  int (*set)(sensor_t *,int);
  int (*get)(const camera_status_t &);
};
const CameraTuning cameraTunings[]={
  {"brightness","c_bright",-2,2,[](sensor_t *s,int x){return s->set_brightness(s,x);},[](const camera_status_t &v){return int(v.brightness);}},
  {"contrast","c_contrast",-2,2,[](sensor_t *s,int x){return s->set_contrast(s,x);},[](const camera_status_t &v){return int(v.contrast);}},
  {"saturation","c_sat",-2,2,[](sensor_t *s,int x){return s->set_saturation(s,x);},[](const camera_status_t &v){return int(v.saturation);}},
  {"sharpness","c_sharp",-2,2,[](sensor_t *s,int x){return s->set_sharpness(s,x);},[](const camera_status_t &v){return int(v.sharpness);}},
  {"denoise","c_denoise",0,8,[](sensor_t *s,int x){return s->set_denoise(s,x);},[](const camera_status_t &v){return int(v.denoise);}},
  {"quality","c_quality",10,40,[](sensor_t *s,int x){return s->set_quality(s,x);},[](const camera_status_t &v){return int(v.quality);}},
  {"awb","c_awb",0,1,[](sensor_t *s,int x){return s->set_whitebal(s,x);},[](const camera_status_t &v){return int(v.awb);}},
  {"awbGain","c_awbgain",0,1,[](sensor_t *s,int x){return s->set_awb_gain(s,x);},[](const camera_status_t &v){return int(v.awb_gain);}},
  {"wbMode","c_wbmode",0,4,[](sensor_t *s,int x){return s->set_wb_mode(s,x);},[](const camera_status_t &v){return int(v.wb_mode);}},
  {"aec","c_aec",0,1,[](sensor_t *s,int x){return s->set_exposure_ctrl(s,x);},[](const camera_status_t &v){return int(v.aec);}},
  {"aec2","c_aec2",0,1,[](sensor_t *s,int x){return s->set_aec2(s,x);},[](const camera_status_t &v){return int(v.aec2);}},
  {"aeLevel","c_aelevel",-2,2,[](sensor_t *s,int x){return s->set_ae_level(s,x);},[](const camera_status_t &v){return int(v.ae_level);}},
  {"aecValue","c_aecval",0,1200,[](sensor_t *s,int x){return s->set_aec_value(s,x);},[](const camera_status_t &v){return int(v.aec_value);}},
  {"agc","c_agc",0,1,[](sensor_t *s,int x){return s->set_gain_ctrl(s,x);},[](const camera_status_t &v){return int(v.agc);}},
  {"agcGain","c_agcgain",0,30,[](sensor_t *s,int x){return s->set_agc_gain(s,x);},[](const camera_status_t &v){return int(v.agc_gain);}},
  // OV3660: written straight to the 10-bit gain-ceiling register 0x3A18 (default 248);
  // 0-6 there means almost no gain and a black picture (seen 2026-12-07). OV2640: 0-6.
  {"gainCeiling","c_gainceil2",0,1023,[](sensor_t *s,int x){return s->set_gainceiling(s,gainceiling_t(x));},[](const camera_status_t &v){return int(v.gainceiling);}},
  {"bpc","c_bpc",0,1,[](sensor_t *s,int x){return s->set_bpc(s,x);},[](const camera_status_t &v){return int(v.bpc);}},
  {"wpc","c_wpc",0,1,[](sensor_t *s,int x){return s->set_wpc(s,x);},[](const camera_status_t &v){return int(v.wpc);}},
  {"rawGma","c_rawgma",0,1,[](sensor_t *s,int x){return s->set_raw_gma(s,x);},[](const camera_status_t &v){return int(v.raw_gma);}},
  {"lenc","c_lenc",0,1,[](sensor_t *s,int x){return s->set_lenc(s,x);},[](const camera_status_t &v){return int(v.lenc);}},
  {"effect","c_effect",0,6,[](sensor_t *s,int x){return s->set_special_effect(s,x);},[](const camera_status_t &v){return int(v.special_effect);}},
};
// Reapplies saved controls; a control that was never saved keeps the sensor default.
void applySavedTuning(sensor_t *s){
  nvs_handle_t nvs;if(nvs_open("masthead",NVS_READONLY,&nvs)!=ESP_OK)return;
  for(const auto &t:cameraTunings){int16_t x;if(nvs_get_i16(nvs,t.key,&x)==ESP_OK&&x>=t.low&&x<=t.high)t.set(s,x);}
  nvs_close(nvs);
}
