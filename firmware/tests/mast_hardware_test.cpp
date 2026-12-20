#include "../src/mast/MastHardware.h"
#include <cassert>
#include <cstdio>
#include <initializer_list>
MockGPIO GPIO;static uint32_t hz;static bool failChannel=false;
static uint32_t configurations[6]={}, dutyWrites[6]={}, duty[6]={};
// Model the SDK behavior: pin mode and LEDC stop do not clear matrix routing.
void pinMode(uint8_t pin,int){GPIO.enable&=~(uint32_t(1)<<pin);}
void ledcDetachPin(uint8_t pin){GPIO.func_out_sel_cfg[pin].func_sel=256;}
int ledc_timer_config(const ledc_timer_config_t*t){hz=t->freq_hz;return ESP_OK;}
int ledc_channel_config(const ledc_channel_config_t*c){
  GPIO.enable|=uint32_t(1)<<c->gpio_num;GPIO.func_out_sel_cfg[c->gpio_num].func_sel=73+c->channel;
  ++configurations[c->channel];duty[c->channel]=c->duty;
  return failChannel?-1:ESP_OK;
}
int ledc_stop(int,int,int){return ESP_OK;}
int ledc_set_duty(int,int channel,uint32_t value){++dutyWrites[channel];duty[channel]=value;return ESP_OK;}
int ledc_update_duty(int,int){return ESP_OK;}
uint32_t ledc_get_freq(int,int){return hz;}
void off(const mast::Hardware&h,int pin){assert(!h.outputEnabled(pin));assert(h.outputSignal(pin)==256);}
int main(){
  mast::Hardware h;GPIO.enable=(1<<10)|(1<<13);GPIO.func_out_sel_cfg[10].func_sel=77;GPIO.func_out_sel_cfg[13].func_sel=78;
  h.begin();off(h,10);off(h,13);
  if(mast::Hardware::outputsLocked){
    mast::Controller armedRequest;armedRequest.enabled=true;
    assert(!h.start(armedRequest)&&!h.startTest(10,1500,50)&&!h.startTest(13,1500,50));
    assert(!h.write(armedRequest,500)&&!h.writeTest(1600));
    off(h,10);off(h,13);assert(!h.frequencyHz()&&!h.secondAxisPending());
    for(unsigned channel:{4u,5u})assert(!configurations[channel]&&!dutyWrites[channel]);
    puts("Mast lockout passed: arm, both pulse tests and writes leave both PWM routes detached.");
    return 0;
  }
  for(int pin:{13,10,13,10}){
    assert(h.startTest(pin,1500,50));int other=pin==10?13:10;
    assert(h.outputEnabled(pin));assert(h.outputSignal(pin)==(pin==10?77:78));off(h,other);
    assert(h.frequencyHz()==50);assert(h.writeTest(1600));
  }
  assert(!h.startTest(12,1500,50));off(h,10);off(h,13);assert(!h.writeTest(1500));
  failChannel=true;assert(!h.startTest(13,1500,50));off(h,10);off(h,13);
  failChannel=false;assert(h.startTest(10,1500,50));h.stop();off(h,10);off(h,13);assert(h.frequencyHz()==0);

  mast::Calibration measured;
  measured.pan={650,850,1050,-90,70,true,-63,51,1.5F};
  measured.tilt={1300,1500,1550,-15,20,false,-18,24,1};
  measured.frequencyHz=50;measured.speedDeciDegPerSec=20;
  measured.modelsVerified=measured.clearanceVerified=true;
  mast::Controller controller;assert(controller.configure(measured));
  assert(controller.reference(42,100,true));
  controller.awaitingOperator=false;
  const auto panStarts=configurations[4],tiltStarts=configurations[5];
  const auto panWrites=dutyWrites[4],tiltWrites=dutyWrites[5];
  assert(h.start(controller));
  // Pan starts at once; tilt waits SECOND_AXIS_DELAY_MS so the two servo surges never add.
  assert(h.outputEnabled(10)&&!h.outputEnabled(13)&&h.frequencyHz()==50&&h.secondAxisPending());
  assert(duty[4]==850u*50*16384/1000000);
  for(uint32_t now=120;now<=600;now+=20){
    controller.tick(now,true,true);
    if(now%100==0)assert(controller.command({42,now,mast::Operation::KEEPALIVE,0,0},now,true));
    assert(h.write(controller,now));
    assert(h.outputEnabled(13)==(now>=120+mast::Hardware::SECOND_AXIS_DELAY_MS));
  }
  assert(!h.secondAxisPending()&&duty[5]==1500u*50*16384/1000000);
  assert(controller.targetPan==0&&controller.targetTilt==0);
  assert(configurations[4]==panStarts+1&&configurations[5]==tiltStarts+1);
  assert(dutyWrites[4]==panWrites&&dutyWrites[5]==tiltWrites);
  for(uint32_t now=620;now<=1360;now+=20){
    controller.tick(now,true,true);
    assert(h.write(controller,now));
  }
  assert(controller.reason==mast::Reason::LEASE);
  off(h,10);off(h,13);
  assert(!controller.command({42,1500,mast::Operation::KEEPALIVE,0,0},1360,true));
  assert(configurations[4]==panStarts+1&&configurations[5]==tiltStarts+1);
  // An in-place arm restarts the PWM at the last commanded pose, not at neutral.
  assert(controller.setPose(930,1520));
  assert(controller.reference(43,2000,true,true)&&h.start(controller));
  assert(duty[4]==930u*50*16384/1000000&&!h.outputEnabled(13));
  const auto heldPan=dutyWrites[4],heldTilt=dutyWrites[5];
  for(uint32_t now=2020;now<=2700;now+=20){controller.tick(now,true,true);assert(h.write(controller,now));}
  assert(h.outputEnabled(13)&&duty[5]==1520u*50*16384/1000000);
  assert(dutyWrites[4]==heldPan&&dutyWrites[5]==heldTilt);
  // A stop before the delay leaves tilt never started, and a new arm staggers again.
  h.stop();off(h,10);off(h,13);
  assert(controller.setPose(930,1520)||controller.enabled);
  controller.stop(mast::Reason::STOPPED);
  assert(controller.reference(44,3000,true,true)&&h.start(controller));
  assert(h.write(controller,3000)&&h.write(controller,3100)&&!h.outputEnabled(13));
  h.stop();off(h,10);off(h,13);assert(!h.secondAxisPending());
  assert(h.start(controller)&&h.write(controller,3200)&&!h.outputEnabled(13));
  assert(h.write(controller,3500)&&h.outputEnabled(13));
  h.stop();
  puts("Mast hardware passed: single-axis isolation, pan-then-tilt staggered start, stable saved-neutral PWM on both pins, and one clean detach on lease expiry.");
}
