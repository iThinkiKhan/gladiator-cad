#pragma once
// Included in the S3 namespace, after control/power/sensor state declarations.
mast::Controller mastController;
mast::PulseTest mastTest;
mast::Hardware mastHardware;
uint32_t mastGeneration=0,mastRejected=0;
uint32_t mastOwner=0;
String mastProfileJson,mastAction="No measured calibration saved";
// Last commanded pulses. SG90s report no position, so this is all an in-place arm can use.
struct MastPose{uint16_t panUs,tiltUs;uint8_t panPin,tiltPin;};
MastPose mastPose={},mastPoseStored={};
bool mastPoseKnown=false;
void loadMastPose(){
  Preferences p;if(!p.begin("mast-v1",true))return;
  MastPose v={};const bool ok=p.getBytesLength("pose")==sizeof(v)&&p.getBytes("pose",&v,sizeof(v))==sizeof(v);p.end();
  const auto &c=mastController.calibration;
  if(!ok||v.panPin!=c.panPin||v.tiltPin!=c.tiltPin||v.panUs<500||v.panUs>2575||v.tiltUs<500||v.tiltUs>2575||
     !mastController.setPose(v.panUs,v.tiltUs))return;
  mastPose=mastPoseStored=v;mastPoseKnown=true;
}
// Writes flash only once the pose has settled, or as soon as the outputs are off.
void saveMastPose(uint32_t now){
  static uint32_t changedAt=0;static MastPose seen={};
  if(mastController.enabled)mastPoseKnown=true;
  if(mastPoseKnown){
    const auto &c=mastController.calibration;
    mastPose={mastController.panPulse(),mastController.tiltPulse(),c.panPin,c.tiltPin};
  }
  if(!mastPoseKnown||!memcmp(&mastPose,&mastPoseStored,sizeof(mastPose)))return;
  if(memcmp(&mastPose,&seen,sizeof(mastPose))){seen=mastPose;changedAt=now;}
  if(mastController.enabled&&uint32_t(now-changedAt)<1000)return;
  Preferences p;if(!p.begin("mast-v1",false))return;
  if(p.putBytes("pose",&mastPose,sizeof(mastPose))==sizeof(mastPose))mastPoseStored=mastPose;
  p.end();
}
bool mastCalibrationInhibitsDrive(){return mastTest.enabled&&mastTest.batteryOverride;}
bool mastPowerSampleFresh(){
  const auto &p=sensorData.power.meta;
  return p.hasSample&&p.health==sensors::SensorHealth::OK&&uint32_t(millis()-p.lastUpdateMs)<250;
}
bool mastPowerSafe(){return mastPowerSampleFresh()&&!batteryInhibitsMotion();}
bool mastSafe(){return !mast::Hardware::outputsLocked&&mastPowerSafe()&&gatewayLink.online();}
bool mastCommissionReady(bool overrideBattery){
  if(mast::Hardware::outputsLocked)return false;
  const bool tracksStopped=!commandArmed&&!commandDeadman&&!leftMotor.currentPercent&&!rightMotor.currentPercent&&!targetLeftPercent&&!targetRightPercent;
  return mast::manualTestReady(mastPowerSampleFresh(),batteryInhibitsMotion(),tracksStopped,overrideBattery);
}
bool mastCommissionSafe(){return mastCommissionReady(mastCalibrationInhibitsDrive());}
String mastJson(){
  JsonDocument d;d["schema"]=1;d["s3Ms"]=millis();d["enabled"]=mastController.enabled;
  d["outputsLocked"]=bool(mast::Hardware::outputsLocked);
  const bool positions=mastController.calibration.pulsePositions;
  const bool manualPan=mastController.calibration.manualPanEnabled();
  d["calibrated"]=mastController.calibrated&&!positions;d["referenced"]=mastController.referenced;
  d["positionsReady"]=mastController.calibrated&&positions;
  d["controlMode"]=manualPan?"manual-pan":positions?"saved-positions":"angles";
  d["rateJogS3Ready"]=mastController.calibrated&&!positions;
  d["armInPlace"]=!mast::Hardware::outputsLocked;d["poseKnown"]=mastPoseKnown;
  if(positions){d["commandedPanPercent"]=mastController.pan;d["commandedTiltPercent"]=mastController.tilt;
    d["commandedPanUs"]=mastController.panPulse();d["commandedTiltUs"]=mastController.calibration.tilt.pulse(mastController.tilt);}
  if(manualPan)d["commandedPanUs"]=mastController.panPulse();
  d["testActive"]=mastTest.enabled;d["testPin"]=mastTest.pin;
  d["testPulseUs"]=mastTest.pulseUs;d["testTargetUs"]=mastTest.targetUs;
  d["testMinUs"]=mastTest.minUs;d["testMaxUs"]=mastTest.maxUs;
  d["testRangeMinUs"]=500;d["testRangeMaxUs"]=2575;d["testJogRequiresPin"]=true;d["testOverrideSupported"]=!mast::Hardware::outputsLocked;
  d["testBatteryOverride"]=mastCalibrationInhibitsDrive();
  d["testReason"]=mast::name(mastTest.reason);d["testMaxTickMs"]=mastTest.maxTickMs;
  // Hardware registers, not position feedback or a measured electrical waveform.
  d["gpio10OutputEnabled"]=mastHardware.outputEnabled(10);d["gpio13OutputEnabled"]=mastHardware.outputEnabled(13);
  d["gpio10OutputSignal"]=mastHardware.outputSignal(10);d["gpio13OutputSignal"]=mastHardware.outputSignal(13);
  d["pwmFrequencyHz"]=mastHardware.frequencyHz();
  d["owner"]=mastOwner;
  if(mast::Hardware::outputsLocked)d["action"]="Mast outputs locked for drive bench";
  else d["action"]=mastAction;
  d[positions?"speedPercentPerSec":"speedDegPerSec"]=mastController.calibration.speedDeciDegPerSec/(positions?1.0F:10.0F);
  d["panRatio"]=1.5F;d["panPin"]=mastController.calibration.panPin;d["tiltPin"]=mastController.calibration.tiltPin;
  if(mastProfileJson.length()){JsonDocument profile;if(!deserializeJson(profile,mastProfileJson))d[positions?"positionProfile":"profile"]=profile.as<JsonVariantConst>();}
  d["scanning"]=false;d["session"]=mastController.session;
  d["awaitingOperator"]=mastController.awaitingOperator;
  d["sequence"]=mastController.sequence;d["reason"]=mast::name(mastController.reason);
  d["rejected"]=mastRejected;d["safe"]=mastSafe();
  // Positions are commanded estimates; SG90 has no position feedback.
  if(!positions){
    if(!manualPan)d["commandedPanDeg"]=mastController.pan/10;
    // Older proportional clients check numeric zero when arming at neutral.
    else if(!mastController.enabled||mastController.pan==0)d["commandedPanDeg"]=0;
    d["commandedTiltDeg"]=mastController.tilt/10;
  }
  const auto &c=mastController.calibration;
  if(!positions){d["panMinDeg"]=c.pan.minDeciDeg/10.0F;d["panMaxDeg"]=c.pan.maxDeciDeg/10.0F;
    d["tiltMinDeg"]=c.tilt.minDeciDeg/10.0F;d["tiltMaxDeg"]=c.tilt.maxDeciDeg/10.0F;}
  String out;serializeJson(d,out);return out;
}
bool mastInteger(JsonVariantConst v,int low,int high,int &out){
  if(!v.is<int>())return false;out=v.as<int>();return out>=low&&out<=high;
}
bool mastAxis(JsonVariantConst obj,mast::Axis &a,int ceiling){
  int lo,neutral,hi,mn,mx;
  if(!mastInteger(obj["lowUs"],500,2575,lo)||!mastInteger(obj["neutralUs"],500,2575,neutral)||
     !mastInteger(obj["highUs"],500,2575,hi)||!mastInteger(obj["minDeciDeg"],-ceiling,0,mn)||
     !mastInteger(obj["maxDeciDeg"],0,ceiling,mx)||!obj["reversed"].is<bool>())return false;
  a.lowUs=lo;a.neutralUs=neutral;a.highUs=hi;a.minDeciDeg=mn;a.maxDeciDeg=mx;
  a.reversed=obj["reversed"].as<bool>();return a.valid(ceiling);
}
#include "MastProfiles.h"
bool mastSerial(const String &line){
  if(!line.startsWith("mast"))return false;
  ControlGuard guard;
  if(line=="mast-status"){Serial.println(mastJson());return true;}
  if(line=="mast-stop"){mastController.stop(mast::Reason::STOPPED);mastTest.stop();mastHardware.stop();Serial.println(mastJson());return true;}
  if(mast::Hardware::outputsLocked){Serial.println("Mast outputs locked for drive bench.");return true;}
  if(line.startsWith("mast-test ")){
    int pin,first,low,high,hz;char extra;
    bool ok=!mastController.enabled&&sscanf(line.c_str(),"mast-test %d %d %d %d %d %c",&pin,&first,&low,&high,&hz,&extra)==5&&
      mastTest.start(pin,first,low,high,hz,millis(),mastCommissionSafe());
    if(ok&&!mastHardware.startTest(pin,first,hz)){mastTest.stop();mastHardware.stop();ok=false;}
    Serial.println(ok?"USB pulse test active for 10 seconds after each jog; other output stays off.":"USB test rejected: stop first, disarm tracks, restore power data; pin 10/13 and bounded pulse/frequency required.");
    Serial.println(mastJson());return true;
  }
  if(line.startsWith("mast-jog ")){
    int us;char extra;bool ok=sscanf(line.c_str(),"mast-jog %d %c",&us,&extra)==1&&mastTest.jog(us,millis(),mastCommissionSafe());
    Serial.println(ok?"USB pulse target accepted.":"USB jog rejected: active test, safe power/tracks and target inside test window required.");return true;
  }
  if(line.startsWith("mast-config ")){
    Serial.println(saveMastProfile(line.substring(12))?"Measured calibration saved; outputs remain off.":mastAction);return true;
  }
  if(line=="mast-reference CONFIRM_NEUTRAL"){
    if(mastTest.enabled){Serial.println("Stop USB pulse test before normal mast reference.");return true;}
    mastGeneration=gatewayLink.generation();
    if(!mastController.reference(esp_random()|1,millis(),mastSafe())){Serial.println("Mast reference rejected: verify calibration, S3 SAFE, power and link.");return true;}
    if(!mastHardware.start(mastController)){mastController.stop(mast::Reason::HARDWARE);mastHardware.stop();}
    Serial.println(mastJson());return true;
  }
  Serial.println("Mast USB: mast-status | mast-test PIN FIRST_US MIN_US MAX_US HZ | mast-jog US | mast-stop | mast-config {measured calibration} | mast-reference CONFIRM_NEUTRAL");return true;
}
void serviceMast(){
  ControlGuard guard;
  uint32_t now=millis();bool safe=mastSafe();
  gateway::PendingMastConfig configRequest;
  for(unsigned budget=0;budget<2&&gatewayLink.takeMastConfig(configRequest);++budget){
    if(configRequest.generation!=gatewayLink.generation()||uint32_t(millis()-configRequest.receivedMs)>1000){++mastRejected;continue;}
    mastConfigureAction(configRequest.json);
  }
  now=millis();safe=mastSafe(); // Configuration/test start may timestamp after entry.
  if(mastTest.enabled){
    mastTest.tick(now,mastCommissionSafe());
    if(!mastTest.enabled){mastHardware.stop();mastAction=String("Pulse test stopped: ")+mast::name(mastTest.reason);}
    else if(!mastHardware.writeTest(uint16_t(lroundf(mastTest.pulseUs)))){mastTest.stop(mast::Reason::HARDWARE);mastHardware.stop();mastAction="Pulse test stopped: PWM failure";}
    if(mastPoseKnown){
      if(mastTest.pin==mastPose.panPin)mastPose.panUs=uint16_t(lroundf(mastTest.pulseUs));
      else if(mastTest.pin==mastPose.tiltPin)mastPose.tiltUs=uint16_t(lroundf(mastTest.pulseUs));
      mastController.setPose(mastPose.panUs,mastPose.tiltUs);
    }
    gateway::PendingMast ignored;for(unsigned budget=0;budget<4&&gatewayLink.takeMast(ignored);++budget){
      if(ignored.command.operation==mast::Operation::STOP){mastTest.stop();mastHardware.stop();}else ++mastRejected;}
    static uint32_t lastTest=0;if(uint32_t(now-lastTest)>=50){lastTest=now;gatewayLink.setMast(mastJson());}
    return;
  }
  // Evaluate expiry/generation BEFORE queued commands can renew a dead session.
  mastController.tick(now,safe,mastGeneration==gatewayLink.generation());
  gateway::PendingMast request;
  for(unsigned budget=0;budget<4&&gatewayLink.takeMast(request);++budget){
    const uint32_t commandNow=millis(); // RX task may timestamp after tick's sample.
    if(request.command.operation==mast::Operation::STOP){mastController.stop(mast::Reason::STOPPED);mastTest.stop();mastHardware.stop();mastOwner=0;continue;}
    if(request.command.operation==mast::Operation::ENABLE||request.command.operation==mast::Operation::ENABLE_POSITIONS){
      const bool modeMatches=(request.command.operation==mast::Operation::ENABLE_POSITIONS)==mastController.calibration.pulsePositions;
      const bool inPlace=request.command.pan==mast::ENABLE_IN_PLACE;
      if(inPlace&&!mastPoseKnown)mastAction="No saved pose: arm once at neutral first";
      if(modeMatches&&(!inPlace||mastPoseKnown)&&!mastTest.enabled&&request.generation==gatewayLink.generation()&&uint32_t(commandNow-request.receivedMs)<=150&&
        mastController.reference(esp_random()|1,commandNow,safe,inPlace)){
        mastGeneration=gatewayLink.generation();mastOwner=request.command.session;mastController.awaitingOperator=false;
        if(!mastHardware.start(mastController)){mastController.stop(mast::Reason::HARDWARE);mastHardware.stop();}
      }else ++mastRejected;
      continue;
    }
    if(request.generation!=mastGeneration||uint32_t(commandNow-request.receivedMs)>150||
       !mastController.command(request.command,commandNow,safe))++mastRejected;
  }
  if(!mastHardware.write(mastController,now)){mastController.stop(mast::Reason::HARDWARE);mastHardware.stop();}
  saveMastPose(now);
  static uint32_t last=0;if(uint32_t(now-last)>=50){last=now;gatewayLink.setMast(mastJson());}
}
