// IMU calibration-save pacing (S3 Mast operator v16, 2026-11-20).
// Saves right after a (re)configure lined up with BNO085 hub resets, and a failed
// save (bounded to 500 ms by scripts/bounded_sh2.py) was retried every loop pass,
// starving the shared sensor task. Host build: tests/run_imu_save_backoff_test.py.
#include "BNO085Sensor.h"
#include "SensorProgress.h"
#include <cassert>
#include <cstdio>
TwoWire Wire;ImuMock imuMock;uint32_t mockNow=100;
namespace sensors {volatile uint32_t sensorStep=0,sensorOperation=0;}
uint32_t millis(){return mockNow;}int64_t esp_timer_get_time(){static int64_t sub;return int64_t(mockNow)*1000+(++sub%100);}
static int saveAttempts=0,saveResult=SH2_OK;
extern "C" {
int sh2_setSensorCallback(sh2_SensorCallback_t*,void*){return SH2_OK;}
void sh2_service(){}
int sh2_setCalConfig(uint8_t){return SH2_OK;}
int sh2_getCalConfig(uint8_t *b){*b=7;return SH2_OK;}
int sh2_saveDcdNow(){++saveAttempts;return saveResult;}
int sh2_decodeSensorEvent(sh2_SensorValue_t*,const sh2_SensorEvent_t*){return SH2_ERR;}
}
using namespace sensors;
// Every report fresh, game/gyro at accuracy 3: the driver would like to save.
static void converged(ImuData &d){
 d.meta.good(mockNow);
 for(auto &r:d.reports){r.hasSample=true;r.lastUpdateMs=mockNow;r.native.status=3;}
 d.gameDerived.valid=true;d.derived.valid=true;
}
static void run(BNO085Sensor &drv,ImuData &d,uint32_t ms){for(uint32_t t=0;t<ms;t+=50){mockNow+=50;converged(d);drv.update();}}
int main(){
 I2CBus bus;
 {
  ImuData d;BNO085Sensor drv(bus,d);imuMock.failReport=-1;
  drv.update();assert(d.meta.online);
  run(drv,d,9900);assert(saveAttempts==0&&"no save in the first 10 s after configure");
  run(drv,d,300);assert(saveAttempts==1&&d.calibration.saves==1&&d.calibration.savedAccuracy==3);
  run(drv,d,30000);assert(saveAttempts==1&&"accuracy already saved: no repeat");
  imuMock.reset=true;mockNow+=50;converged(d);drv.update();assert(d.resetCount==1&&d.meta.online);
  assert(d.calibration.savedAccuracy==3&&"saved level survives a hub reset");
  run(drv,d,30000);assert(saveAttempts==1&&"no re-save of the same accuracy after a hub reset");
 }
 {
  saveAttempts=0;saveResult=SH2_ERR;
  ImuData d;BNO085Sensor drv(bus,d);drv.update();assert(d.meta.online);
  run(drv,d,10200);assert(saveAttempts==1&&d.calibration.saveErrors==1);
  run(drv,d,59000);assert(saveAttempts==1&&"a failed save is not retried every loop pass");
  saveResult=SH2_OK;run(drv,d,1500);assert(saveAttempts==2&&d.calibration.saves==1&&d.calibration.savedAccuracy==3);
 }
 puts("IMU save pacing passed: 10 s settle after configure, one save per accuracy level, kept across hub resets, 60 s back-off after a failed save.");
}
