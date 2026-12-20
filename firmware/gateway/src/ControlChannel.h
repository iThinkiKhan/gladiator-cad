#pragma once
// Real-time operator channel bound to the field network. Mast and track commands use the
// same S3 relay queue as their HTTP endpoints. Replies carry cached receiver state.
#include "ControlDatagram.h"
#include "DriveDatagram.h"

// Caller holds stateMutex. Mirrors the freshness rules of GET /api/mast without copying JSON.
controlgram::Status controlStatus(){
  controlgram::Status out;
  const cJSON *m=cJSON_GetObjectItemCaseSensitive(robotCache,"mast");
  if(!m)return out;
  auto yes=[&](const char *key){return cJSON_IsTrue(cJSON_GetObjectItemCaseSensitive(m,key));};
  auto number=[&](const char *key){auto v=cJSON_GetObjectItemCaseSensitive(m,key);return cJSON_IsNumber(v)?v->valuedouble:0.0;};
  const uint32_t age=nowMs()-topicReceived[5];
  const bool fresh=state.receivedUs&&esp_timer_get_time()-state.receivedUs<250000&&age<250&&number("sourceAgeMs")+age<250;
  using namespace controlgram;
  out.flags=uint16_t((fresh?FRESH:0)|(yes("safe")?SAFE:0)|(yes("calibrated")?CALIBRATED:0)|
    (yes("rateJogS3Ready")?RATE_JOG:0)|(yes("armInPlace")?ARM_IN_PLACE:0)|(yes("poseKnown")?POSE_KNOWN:0)|
    (yes("enabled")?ENABLED:0)|(yes("testActive")?TEST_ACTIVE:0));
  out.owner=uint32_t(number("owner"));out.session=uint32_t(number("session"));out.sequence=uint32_t(number("sequence"));
  return out;
}

// The mast topic can lag under drive load. Only retain a compatible report briefly,
 // and clear it immediately when the robot changes or reports incompatible outputs.
constexpr uint32_t mastReportHoldMs = 1000;
uint32_t mastLockSeenMs = 0, mastControlSeenMs = 0, mastReportBoot = 0;

// Caller holds stateMutex.
drivegram::Status driveStatus() {
  drivegram::Status out;
  out.flags = drivegram::PowerSelectable;
  out.gatewayBoot = bootId;
  out.robotBoot = state.peerBootId;
  const auto* controller = cJSON_GetObjectItemCaseSensitive(robotCache, "controller");
  if (!controller || !out.gatewayBoot || !out.robotBoot || !state.receivedUs ||
      esp_timer_get_time() - state.receivedUs >= drivegram::maxSampleAgeMs * 1000 ||
      state.active == Transport::NONE) return out;

  auto field = [&](const char* key) { return cJSON_GetObjectItemCaseSensitive(controller, key); };
  out.epoch = uint32_t(cJSON_GetNumberValue(field("epoch")));
  out.client = uint32_t(cJSON_GetNumberValue(field("client")));
  out.s3Ms = uint32_t(cJSON_GetNumberValue(field("s3Ms")));
  if (!out.epoch) return out;
  out.flags |= drivegram::Fresh;
  const auto mast = controlStatus();
  const auto* mastJson = cJSON_GetObjectItemCaseSensitive(robotCache, "mast");
  const bool reportLocked = cJSON_IsTrue(cJSON_GetObjectItemCaseSensitive(mastJson, "outputsLocked")) &&
      cJSON_IsFalse(cJSON_GetObjectItemCaseSensitive(mastJson, "enabled")) &&
      cJSON_IsFalse(cJSON_GetObjectItemCaseSensitive(mastJson, "testActive")) &&
      cJSON_IsFalse(cJSON_GetObjectItemCaseSensitive(mastJson, "gpio10OutputEnabled")) &&
      cJSON_IsFalse(cJSON_GetObjectItemCaseSensitive(mastJson, "gpio13OutputEnabled"));
  const bool reportControl =
      cJSON_IsFalse(cJSON_GetObjectItemCaseSensitive(mastJson, "outputsLocked")) &&
      cJSON_IsTrue(cJSON_GetObjectItemCaseSensitive(mastJson, "armInPlace")) &&
      cJSON_IsFalse(cJSON_GetObjectItemCaseSensitive(mastJson, "testActive"));
  if (mastReportBoot != out.robotBoot) {
    mastReportBoot = out.robotBoot;
    mastLockSeenMs = mastControlSeenMs = 0;
  }
  const uint32_t now = nowMs();
  if (!reportLocked) mastLockSeenMs = 0;
  else if (mast.flags & controlgram::FRESH) mastLockSeenMs = now;
  if (!reportControl) mastControlSeenMs = 0;
  else if (mast.flags & controlgram::FRESH) mastControlSeenMs = now;
  if (mastLockSeenMs && now - mastLockSeenMs < mastReportHoldMs) out.flags |= drivegram::MastLocked;
  if (mastControlSeenMs && now - mastControlSeenMs < mastReportHoldMs) out.flags |= drivegram::MastControlAvailable;
  const auto* assist = cJSON_GetObjectItemCaseSensitive(robotCache, "assist");
  if (assist && now - topicReceived[6] < mastReportHoldMs) {
    out.flags |= drivegram::ModeSelectable |
        drivegram::modeFlags(uint8_t(cJSON_GetNumberValue(cJSON_GetObjectItemCaseSensitive(assist, "mode"))));
    if (cJSON_IsTrue(cJSON_GetObjectItemCaseSensitive(assist, "holding"))) out.flags |= drivegram::HeadingHold;
  }
  const bool armed = cJSON_IsTrue(field("armed"));
  const char* mode = cJSON_GetStringValue(field("state"));
  const bool inhibit = !drivegram::mastCompatible(out.flags) || cJSON_IsTrue(field("batteryLockout"));
  if (armed) out.flags |= drivegram::Armed;
  if (inhibit) out.flags |= drivegram::Inhibited;
  if (!inhibit && !armed && mode && !strcmp(mode, "SAFE") &&
      !cJSON_IsTrue(field("deadman")) && cJSON_GetNumberValue(field("leftPercent")) == 0 &&
      cJSON_GetNumberValue(field("rightPercent")) == 0) out.flags |= drivegram::Armable;
  return out;
}

void replyDrive(int fd, const uint8_t* bytes, size_t size, const sockaddr_in& peer, socklen_t length) {
  const bool poll = bytes[3] == drivegram::pollKind && size == controlgram::POLL_SIZE;
  drivegram::Command command;
  if (!poll && !drivegram::decode(bytes, size, command)) return;

  lock();
  auto status = driveStatus();
  if (!poll && drivegram::canRelay(command, status)) {
    robotlink::Control control;
    control.epoch = command.epoch;
    control.client = command.client;
    control.sequence = command.sequence;
    control.observedMs = command.observedMs;
    control.operation = command.operation;
    control.deadman = command.deadman;
    control.power = command.power;
    control.mode = static_cast<uint8_t>(command.mode);
    control.left = command.left;
    control.right = command.right;
    const Writer wire = control.encode();
    Request request = {};
    request.type = Type::CONTROL;
    request.queuedMs = nowMs();
    request.size = wire.size;
    memcpy(request.data, wire.data, wire.size);
    xQueueSend(requests, &request, 0);
  }
  unlock();
  status.counter = controlgram::get16(bytes + 4);
  uint8_t reply[drivegram::statusSize];
  drivegram::encode(status, reply);
  sendto(fd, reply, sizeof(reply), 0, reinterpret_cast<const sockaddr*>(&peer), length);
}

void controlChannelTask(void *){
  const int fd=socket(AF_INET,SOCK_DGRAM,IPPROTO_UDP);
  sockaddr_in address={};address.sin_family=AF_INET;address.sin_port=htons(controlgram::PORT);
  inet_pton(AF_INET,FIELD_IP,&address.sin_addr);
  if(fd<0||bind(fd,reinterpret_cast<sockaddr *>(&address),sizeof(address))!=0){
    ESP_LOGE(TAG,"Control channel unavailable: %d",errno);if(fd>=0)::close(fd);vTaskDelete(nullptr);return;
  }
  for(;;){
    uint8_t in[drivegram::commandSize+1];sockaddr_in peer={};socklen_t length=sizeof(peer);
    const int n=recvfrom(fd,in,sizeof(in),0,reinterpret_cast<sockaddr *>(&peer),&length);
    if(n<=0){vTaskDelay(pdMS_TO_TICKS(10));continue;}
    if(otaUpdating||!controlgram::headed(in,size_t(n)))continue;
    if(in[3]==drivegram::pollKind||in[3]==drivegram::commandKind||in[3]==drivegram::legacyCommandKind){
      replyDrive(fd,in,size_t(n),peer,length);continue;
    }
    controlgram::Request command;
    if(!controlgram::decode(in,size_t(n),command))continue;
    bool queued=false;
    if(command.kind==controlgram::MAST){
      mast::Command c;c.session=command.session;c.sequence=command.sequence;
      c.operation=mast::Operation(command.operation);c.pan=command.pan;c.tilt=command.tilt;
      const Writer w=c.encode();Request request={};
      request.type=Type::MAST_CONTROL;request.queuedMs=nowMs();request.size=w.size;
      if(w.size<=sizeof(request.data)){memcpy(request.data,w.data,w.size);queued=xQueueSend(requests,&request,0)==pdTRUE;}
    }
    lock();controlgram::Status status=controlStatus();unlock();
    status.counter=command.counter;if(queued)status.flags|=controlgram::QUEUED;
    uint8_t reply[controlgram::STATUS_SIZE];controlgram::encode(status,reply);
    sendto(fd,reply,sizeof(reply),0,reinterpret_cast<sockaddr *>(&peer),length);
  }
}
