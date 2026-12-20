#pragma once
#include <stdint.h>
#include <math.h>
#include <cmath>
#include <initializer_list>
#include "GladiatorLink.h"

// Head-relative degrees, never servo-shaft degrees. No saved position, auto
// attach, modulo angle, or unbounded rotation. Commissioning pulses are separate.
namespace mast {
constexpr uint32_t LEASE_MS=750,MAX_TICK_MS=100;
constexpr uint32_t JOG_INPUT_MS=325;
constexpr float JOG_RAMP_MS=180.0F;
constexpr uint16_t PAN_JOG_MAX_US_PER_SEC=1200;
constexpr uint32_t REFERENCE_WAIT_MS=10000;
// ENABLE with this value in `pan` arms at the last commanded pose instead of neutral.
constexpr int16_t ENABLE_IN_PLACE=1;
enum class Operation:uint8_t { STOP, HOLD, MOVE, SCAN, KEEPALIVE, RATE, JOG, ENABLE, ENABLE_POSITIONS, RATE_JOG };
enum class Reason:uint8_t { BOOT, READY, STOPPED, LEASE, SAFETY, LINK, TIMING, HARDWARE };
inline const char *name(Reason r){
  switch(r){case Reason::READY:return "ready";case Reason::STOPPED:return "stopped";
    case Reason::LEASE:return "operator lease expired";case Reason::SAFETY:return "S3 safety inhibit";
    case Reason::LINK:return "link changed or lost";case Reason::TIMING:return "loop timing fault";
    case Reason::HARDWARE:return "PWM failure";default:return "boot: position unknown";}
}
struct Axis {
  uint16_t lowUs=0,neutralUs=0,highUs=0;
  int16_t minDeciDeg=0,maxDeciDeg=0;
  bool reversed=false;
  int16_t shaftMinDeciDeg=0,shaftMaxDeciDeg=0;float gearRatio=1;
  bool valid(int16_t ceiling)const{
    // These are validation bounds, NOT a claim about any SG90's usable range.
    const uint16_t neg=reversed?highUs:lowUs,pos=reversed?lowUs:highUs;
    bool shaft=shaftMinDeciDeg||shaftMaxDeciDeg;
    if(shaft&&(!std::isfinite(gearRatio)||gearRatio<1||gearRatio>2||shaftMinDeciDeg>0||shaftMaxDeciDeg<0||
      shaftMinDeciDeg>=shaftMaxDeciDeg||shaftMinDeciDeg< -1800||shaftMaxDeciDeg>1800||
      minDeciDeg<shaftMinDeciDeg*gearRatio||maxDeciDeg>shaftMaxDeciDeg*gearRatio||
      (shaftMinDeciDeg==0?neg!=neutralUs:neg==neutralUs)||(shaftMaxDeciDeg==0?pos!=neutralUs:pos==neutralUs)))return false;
    return lowUs>=500&&highUs<=2575&&lowUs<highUs&&lowUs<=neutralUs&&neutralUs<=highUs&&
      minDeciDeg<=0&&maxDeciDeg>=0&&minDeciDeg<maxDeciDeg&&minDeciDeg>=-ceiling&&maxDeciDeg<=ceiling&&
      (shaft||((minDeciDeg==0?neg==neutralUs:neg!=neutralUs)&&(maxDeciDeg==0?pos==neutralUs:pos!=neutralUs)));
  }
  bool contains(int16_t p)const{return p>=minDeciDeg&&p<=maxDeciDeg;}
  uint16_t pulse(float p)const{
    if(p==0)return neutralUs;
    const float negative=reversed?highUs:lowUs,positive=reversed?lowUs:highUs;
    const bool shaft=shaftMinDeciDeg||shaftMaxDeciDeg;
    if(shaft)p/=gearRatio;
    const float v=p<0?neutralUs+(negative-neutralUs)*p/(shaft?shaftMinDeciDeg:minDeciDeg):
                         neutralUs+(positive-neutralUs)*p/(shaft?shaftMaxDeciDeg:maxDeciDeg);
    return uint16_t(lroundf(v));
  }
  // Inverse of pulse(): the commanded position behind a pulse, held inside the limits.
  float position(uint16_t us)const{
    const int negative=reversed?highUs:lowUs,positive=reversed?lowUs:highUs;
    const int offset=int(us)-neutralUs;
    const bool shaft=shaftMinDeciDeg||shaftMaxDeciDeg;
    float p=0;
    if(offset*(negative-neutralUs)>0)p=float(offset)*(shaft?shaftMinDeciDeg:minDeciDeg)/(negative-neutralUs);
    else if(offset*(positive-neutralUs)>0)p=float(offset)*(shaft?shaftMaxDeciDeg:maxDeciDeg)/(positive-neutralUs);
    if(shaft)p*=gearRatio;
    return fmaxf(minDeciDeg,fminf(maxDeciDeg,p));
  }
};
struct Calibration {
  Axis pan,tilt;uint16_t frequencyHz=0,speedDeciDegPerSec=0;
  uint8_t panPin=10,tiltPin=13;
  bool modelsVerified=false,clearanceVerified=false;
  // Saved-position mode uses signed percent of each recorded neutral-to-end
  // span. These coordinates are NOT degrees or physical position feedback.
  bool pulsePositions=false;
  // Optional manual pan axis in signed microseconds from the saved neutral.
  // The angular pan calibration remains available when this mode is off.
  Axis manualPan;
  uint16_t panJogUsPerSec=0;
  bool manualPanEnabled()const{return panJogUsPerSec!=0;}
  bool valid()const{return (pulsePositions?positionAxesValid():modelsVerified&&clearanceVerified)&&
    pan.valid(450)&&tilt.valid(200)&&frequencyHz>=50&&frequencyHz<=100&&
    speedDeciDegPerSec>=1&&speedDeciDegPerSec<=300&&
    (!manualPanEnabled()||manualPanValid())&&
    ((panPin==10&&tiltPin==13)||(panPin==13&&tiltPin==10));}
  bool manualPanValid()const{
    const auto &a=manualPan;
    const int negativeUs=a.reversed?a.highUs:a.lowUs,positiveUs=a.reversed?a.lowUs:a.highUs;
    return !pulsePositions&&panJogUsPerSec<=PAN_JOG_MAX_US_PER_SEC&&a.valid(2075)&&
      a.neutralUs==pan.neutralUs&&a.reversed==pan.reversed&&
      !a.shaftMinDeciDeg&&!a.shaftMaxDeciDeg&&a.gearRatio==1&&
      a.minDeciDeg==-std::abs(negativeUs-a.neutralUs)&&a.maxDeciDeg==std::abs(positiveUs-a.neutralUs);
  }
  bool positionAxesValid()const{
    for(const Axis *a:{&pan,&tilt}){
      const auto neg=a->reversed?a->highUs:a->lowUs,pos=a->reversed?a->lowUs:a->highUs;
      if(a->shaftMinDeciDeg||a->shaftMaxDeciDeg||a->gearRatio!=1||
         a->minDeciDeg!=(neg==a->neutralUs?0:-100)||a->maxDeciDeg!=(pos==a->neutralUs?0:100))return false;
    }return true;
  }
};
struct Command {
  uint32_t session=0,sequence=0;Operation operation=Operation::STOP;
  int16_t pan=0,tilt=0;
  robotlink::Writer encode()const{robotlink::Writer w;w.u32(session);w.u32(sequence);
    w.u8(uint8_t(operation));w.u8(uint8_t(pan));w.u8(uint16_t(pan)>>8);
    w.u8(uint8_t(tilt));w.u8(uint16_t(tilt)>>8);return w;}
  bool decode(const robotlink::Frame &f){robotlink::Reader r(f);session=r.u32();sequence=r.u32();
    operation=Operation(r.u8());uint16_t p=r.u8();p|=uint16_t(r.u8())<<8;
    uint16_t t=r.u8();t|=uint16_t(r.u8())<<8;pan=int16_t(p);tilt=int16_t(t);return r.done();}
};
// Deliberate commissioning, one positional servo at a time. The operator
// chooses the first pulse; no assumed position or automatic neutral pulse.
// Manual voltage override is limited to a live raw-servo test.
inline bool manualTestReady(bool sampleFresh,bool batteryInhibited,bool tracksStopped,bool overrideBattery){
  return sampleFresh&&tracksStopped&&(overrideBattery||!batteryInhibited);
}
inline bool drivePowerInhibited(bool bench,bool lockout,bool radiosShed,bool manualTest){
  return manualTest||(!bench&&(lockout||radiosShed));
}
class PulseTest {
public:
  bool enabled=false,batteryOverride=false;uint8_t pin=0;uint16_t minUs=0,maxUs=0,hz=0,targetUs=0;
  float pulseUs=0;uint32_t lastTick=0,lastCommand=0,maxTickMs=0;Reason reason=Reason::BOOT;
  bool start(int output,int first,int low,int high,int frequency,uint32_t now,bool safe,bool overrideBattery=false){
    if(enabled||!safe||(output!=10&&output!=13)||low<500||high>2575||low>=high||
       first<low||first>high||frequency<50||frequency>100)return false;
    pin=output;minUs=low;maxUs=high;hz=frequency;pulseUs=first;targetUs=first;
    lastTick=lastCommand=now;maxTickMs=0;reason=Reason::READY;batteryOverride=overrideBattery;enabled=true;return true;
  }
  bool jogPin(int output,int target,uint32_t now,bool safe){
    return output==pin&&jog(target,now,safe);
  }
  bool jog(int target,uint32_t now,bool safe){
    if(!enabled||!safe||uint32_t(now-lastCommand)>=10000||uint32_t(now-lastTick)>MAX_TICK_MS||target<minUs||target>maxUs)return false;
    targetUs=target;lastCommand=now;return true;
  }
  void stop(Reason why=Reason::STOPPED){enabled=false;batteryOverride=false;reason=why;}
  void tick(uint32_t now,bool safe){
    if(!enabled)return;
    const uint32_t dt=now-lastTick;lastTick=now;if(dt>maxTickMs)maxTickMs=dt;
    if(!safe){stop(Reason::SAFETY);return;}
    if(dt>MAX_TICK_MS){stop(Reason::TIMING);return;}
    if(uint32_t(now-lastCommand)>=10000){stop(Reason::LEASE);return;}
    const float step=100.0F*(dt>20?20:dt)/1000.0F; // 100 us/second after first activation.
    pulseUs=pulseUs<targetUs?fminf(pulseUs+step,targetUs):fmaxf(pulseUs-step,targetUs);
  }
};
class Controller {
public:
  Calibration calibration;
  bool calibrated=false,enabled=false,referenced=false,awaitingOperator=false;
  float pan=0,tilt=0;int16_t targetPan=0,targetTilt=0;
  uint32_t session=0,sequence=0;Reason reason=Reason::BOOT;
  const Axis &panAxis()const{return calibration.manualPanEnabled()?calibration.manualPan:calibration.pan;}
  uint16_t panPulse()const{return panAxis().pulse(pan);}
  uint16_t tiltPulse()const{return calibration.tilt.pulse(tilt);}
  bool configure(const Calibration &c){if(enabled||!c.valid())return false;
    // A new profile changes the units, not where the servos were last sent.
    const bool had=calibrated;const uint16_t panUs=had?panPulse():0,tiltUs=had?tiltPulse():0;
    calibration=c;calibrated=true;referenced=false;session=0;
    if(had)setPose(panUs,tiltUs);
    return true;}
  // Records where the servos were last commanded, for arming in place.
  bool setPose(uint16_t panUs,uint16_t tiltUs){
    if(enabled||!calibrated)return false;
    pan=panAxis().position(panUs);tilt=calibration.tilt.position(tiltUs);
    targetPan=int16_t(lroundf(pan));targetTilt=int16_t(lroundf(tilt));return true;
  }
  bool reference(uint32_t token,uint32_t now,bool safe,bool inPlace=false){
    if(enabled||!calibrated||!safe||!token)return false;
    if(!inPlace)pan=tilt=0;
    targetPan=int16_t(lroundf(pan));targetTilt=int16_t(lroundf(tilt));session=token;sequence=0;
    // In place starts as a zero-rate jog, which holds the exact pose without rounding.
    rateJog_=inPlace;panRate_=tiltRate_=0;panVelocity_=tiltVelocity_=0;lastJog_=now;
    enabled=referenced=awaitingOperator=true;lastTick_=lastCommand_=now;reason=Reason::READY;return true;
  }
  void stop(Reason why){enabled=referenced=awaitingOperator=rateJog_=false;session=0;reason=why;}
  bool command(const Command &c,uint32_t now,bool safe){
    if(!enabled||!referenced||!safe||!c.session||c.session!=session||c.sequence<=sequence||
       uint32_t(now-lastCommand_)>=(awaitingOperator?REFERENCE_WAIT_MS:LEASE_MS)||uint32_t(now-lastTick_)>MAX_TICK_MS)return false;
    if(uint8_t(c.operation)>uint8_t(Operation::RATE_JOG)||
       c.operation==Operation::SCAN||c.operation==Operation::ENABLE||c.operation==Operation::ENABLE_POSITIONS)return false;
    // Saved pulse anchors qualify manual bounded aiming and center only.
    // Never interpret an angular target in this mode.
    if(calibration.pulsePositions&&c.operation==Operation::MOVE&&(c.pan||c.tilt))return false;
    if(calibration.manualPanEnabled()&&c.operation==Operation::MOVE&&c.pan)return false;
    if(c.operation==Operation::MOVE&&(!calibration.pan.contains(c.pan)||!calibration.tilt.contains(c.tilt)))return false;
    if(c.operation==Operation::RATE&&(c.pan<1||c.pan>(calibration.pulsePositions?30:300)))return false;
    if(c.operation==Operation::JOG&&(c.pan< -1||c.pan>1||c.tilt< -1||c.tilt>1))return false;
    if(c.operation==Operation::RATE_JOG&&
       (calibration.pulsePositions||c.pan< -100||c.pan>100||c.tilt< -100||c.tilt>100))return false;
    sequence=c.sequence;lastCommand_=now;awaitingOperator=false;
    if(c.operation!=Operation::RATE_JOG&&c.operation!=Operation::KEEPALIVE&&c.operation!=Operation::RATE)rateJog_=false;
    switch(c.operation){
      case Operation::STOP:stop(Reason::STOPPED);break;
      case Operation::HOLD:setJog(0,0,now);break;
      case Operation::MOVE:targetPan=c.pan;targetTilt=c.tilt;break;
      case Operation::KEEPALIVE:break;
      case Operation::RATE:calibration.speedDeciDegPerSec=c.pan;break;
      case Operation::JOG:targetPan=c.pan<0?panAxis().minDeciDeg:c.pan>0?panAxis().maxDeciDeg:int16_t(lroundf(pan));
        targetTilt=c.tilt<0?calibration.tilt.minDeciDeg:c.tilt>0?calibration.tilt.maxDeciDeg:int16_t(lroundf(tilt));break;
      case Operation::RATE_JOG:setJog(c.pan,c.tilt,now);break;
      case Operation::SCAN:case Operation::ENABLE:case Operation::ENABLE_POSITIONS:return false;
    }return true;
  }
  void tick(uint32_t now,bool safe,bool linkSame){
    if(!enabled)return;
    if(!safe){stop(Reason::SAFETY);return;}if(!linkSame){stop(Reason::LINK);return;}
    if(uint32_t(now-lastCommand_)>=(awaitingOperator?REFERENCE_WAIT_MS:LEASE_MS)){stop(Reason::LEASE);return;}
    const uint32_t dt=now-lastTick_;lastTick_=now;
    if(dt>MAX_TICK_MS){stop(Reason::TIMING);return;}
    const float elapsed=dt>20?20:dt;
    const float step=calibration.speedDeciDegPerSec*elapsed/1000.0F;
    const float panSpeed=calibration.manualPanEnabled()?calibration.panJogUsPerSec:calibration.speedDeciDegPerSec;
    const float panStep=panSpeed*elapsed/1000.0F;
    if(rateJog_){
      // A keepalive maintains ownership only. The stick must refresh motion
      // separately, and expiry holds the last setpoint without rounding it.
      if(uint32_t(now-lastJog_)>=JOG_INPUT_MS){panVelocity_=tiltVelocity_=0;return;}
      const float ramp=elapsed/JOG_RAMP_MS;
      const float panBrakingSpan=calibration.manualPanEnabled()?panSpeed*JOG_RAMP_MS/1000.0F:0;
      pan=advanceJog(pan,panRate_,panVelocity_,panStep,ramp,panAxis(),panBrakingSpan);
      tilt=advanceJog(tilt,tiltRate_,tiltVelocity_,step,ramp,calibration.tilt);
      return;
    }
    pan=approach(pan,targetPan,panStep);tilt=approach(tilt,targetTilt,step);
  }
private:
  uint32_t lastTick_=0,lastCommand_=0;
  uint32_t lastJog_=0;
  bool rateJog_=false;
  int16_t panRate_=0,tiltRate_=0;
  float panVelocity_=0,tiltVelocity_=0;
  void setJog(int16_t pan,int16_t tilt,uint32_t now){
    if(!rateJog_||uint32_t(now-lastJog_)>=JOG_INPUT_MS)panVelocity_=tiltVelocity_=0;
    if(!pan)panVelocity_=0;
    if(!tilt)tiltVelocity_=0;
    rateJog_=true;panRate_=pan;tiltRate_=tilt;lastJog_=now;
  }
  static float advanceJog(float angle,int16_t rate,float &velocity,float step,float ramp,const Axis &a,float brakingSpan=0){
    const float effort=fabsf(rate/100.0F);
    float request=effort*(0.35F+0.65F*effort);
    if(brakingSpan>0){
      const float remaining=rate<0?angle-a.minDeciDeg:a.maxDeciDeg-angle;
      request=fminf(request,sqrtf(2*fmaxf(0,remaining)/brakingSpan));
    }
    velocity=approach(velocity,copysignf(request,rate),ramp);
    const float next=angle+step*velocity;
    if(next<a.minDeciDeg||next>a.maxDeciDeg)velocity=0;
    return fmaxf(a.minDeciDeg,fminf(a.maxDeciDeg,next));
  }
  static float approach(float p,float t,float step){return p<t?fminf(p+step,t):fmaxf(p-step,t);}
};
}
