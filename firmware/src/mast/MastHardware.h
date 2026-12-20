#pragma once
#include <Arduino.h>
#include <driver/ledc.h>
#include <soc/gpio_struct.h>
#include "../BoardConfig.h"
#include "../../shared/MastPolicy.h"
namespace mast {
// Existing direct GPIO10/13 wiring.
// PWM is detached on software stops; servo supply/holding torque is not controlled.
class Hardware {
public:
#if defined(GLADIATOR_MAST_LOCKOUT) && GLADIATOR_MAST_LOCKOUT
  static constexpr bool outputsLocked=true;
#else
  static constexpr bool outputsLocked=false;
#endif

  void begin(){detachOutputs();}
  // Outputs start at the controller's current pose: neutral after a normal reference,
  // the last commanded pose after an in-place one. Pan starts at once and tilt
  // SECOND_AXIS_DELAY_MS later: on 2026-12-07 both servos starting together on the shared
  // 5 V header power-cycled the S3 and C6 at every arm. Staggering halves the peak; it is
  // not a substitute for a separate servo supply.
  static constexpr uint32_t SECOND_AXIS_DELAY_MS=300;
  bool start(const Controller &controller){
    const Calibration &c=controller.calibration;
    stop();
    if(outputsLocked)return false;
    ledc_timer_config_t timer={};timer.speed_mode=LEDC_LOW_SPEED_MODE;timer.timer_num=LEDC_TIMER_2;
    timer.duty_resolution=LEDC_TIMER_14_BIT;timer.freq_hz=c.frequencyHz;timer.clk_cfg=LEDC_USE_APB_CLK;
    hz_=c.frequencyHz;
    if(ledc_timer_config(&timer)!=ESP_OK)return false;
    if(!attachAxis(0,c.panPin,controller.panPulse())){stop();return false;}
    attached_=true;tiltPending_=true;pendingStarted_=false;return true;
  }
  bool startTest(uint8_t pin,uint16_t us,uint16_t hz){
    stop();if(outputsLocked||(pin!=board::MAST_PAN&&pin!=board::MAST_TILT))return false;
    ledc_timer_config_t timer={};timer.speed_mode=LEDC_LOW_SPEED_MODE;timer.timer_num=LEDC_TIMER_2;
    timer.duty_resolution=LEDC_TIMER_14_BIT;timer.freq_hz=hz;timer.clk_cfg=LEDC_USE_APB_CLK;hz_=hz;
    if(ledc_timer_config(&timer)!=ESP_OK)return false;
    ledc_channel_config_t ch={};ch.gpio_num=pin;ch.speed_mode=LEDC_LOW_SPEED_MODE;
    ch.channel=pin==board::MAST_PAN?LEDC_CHANNEL_4:LEDC_CHANNEL_5;
    ch.timer_sel=LEDC_TIMER_2;ch.duty=duty(us);
    if(ledc_channel_config(&ch)!=ESP_OK){stop();return false;}
    testChannel_=ch.channel;attached_=true;return true;
  }
  bool writeTest(uint16_t us){return attached_&&ledc_set_duty(LEDC_LOW_SPEED_MODE,testChannel_,duty(us))==ESP_OK&&
    ledc_update_duty(LEDC_LOW_SPEED_MODE,testChannel_)==ESP_OK;}
  void stop(){
    ledc_stop(LEDC_LOW_SPEED_MODE,LEDC_CHANNEL_4,0);ledc_stop(LEDC_LOW_SPEED_MODE,LEDC_CHANNEL_5,0);
    detachOutputs();attached_=false;tiltPending_=false;}
  bool outputEnabled(uint8_t pin)const{return (GPIO.enable&(uint32_t(1)<<pin))!=0;}
  uint16_t outputSignal(uint8_t pin)const{return GPIO.func_out_sel_cfg[pin].func_sel;}
  uint32_t frequencyHz()const{return attached_?ledc_get_freq(LEDC_LOW_SPEED_MODE,LEDC_TIMER_2):0;}
  // True while the second axis is still waiting to start after an arm.
  bool secondAxisPending()const{return attached_&&tiltPending_;}
  bool write(const Controller &c,uint32_t now){
    if(!c.enabled){if(attached_)stop();return true;}
    if(!attached_)return false;
    if(!setChangedDuty(0,LEDC_CHANNEL_4,duty(c.panPulse())))return false;
    if(tiltPending_){
      // The delay counts from the first write after start(), so it needs no clock of its own.
      if(!pendingStarted_){pendingStarted_=true;pendingSince_=now;}
      if(uint32_t(now-pendingSince_)<SECOND_AXIS_DELAY_MS)return true;
      if(!attachAxis(1,c.calibration.tiltPin,c.tiltPulse()))return false;
      tiltPending_=false;return true;
    }
    return setChangedDuty(1,LEDC_CHANNEL_5,duty(c.tiltPulse()));
  }
private:
  bool attachAxis(unsigned axis,uint8_t pin,uint16_t us){
    ledc_channel_config_t ch={};ch.gpio_num=pin;ch.speed_mode=LEDC_LOW_SPEED_MODE;
    ch.channel=axis?LEDC_CHANNEL_5:LEDC_CHANNEL_4;ch.timer_sel=LEDC_TIMER_2;ch.duty=duty(us);
    if(ledc_channel_config(&ch)!=ESP_OK)return false;
    lastDuty_[axis]=ch.duty;return true;
  }
  bool setChangedDuty(unsigned axis,ledc_channel_t channel,uint32_t next){
    if(next==lastDuty_[axis])return true;
    if(ledc_set_duty(LEDC_LOW_SPEED_MODE,channel,next)!=ESP_OK||
       ledc_update_duty(LEDC_LOW_SPEED_MODE,channel)!=ESP_OK)return false;
    lastDuty_[axis]=next;return true;
  }
  static void detachOutputs(){
    // Disabling the pad alone retains its GPIO-matrix LEDC routing. Clear both
    // routes before selecting a new output, including after a previous test.
    ledcDetachPin(board::MAST_PAN);ledcDetachPin(board::MAST_TILT);
    pinMode(board::MAST_PAN,INPUT_PULLDOWN);pinMode(board::MAST_TILT,INPUT_PULLDOWN);
  }
  bool attached_=false,tiltPending_=false,pendingStarted_=false;uint16_t hz_=0;uint32_t pendingSince_=0;
  uint32_t lastDuty_[2]={};
  ledc_channel_t testChannel_=LEDC_CHANNEL_4;
  uint32_t duty(uint16_t us)const{return uint32_t(uint64_t(us)*hz_*16384/1000000);}
};
}
