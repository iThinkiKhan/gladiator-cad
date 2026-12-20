#pragma once
// Real-time control datagrams between an operator handheld and the C6 gateway (UDP).
// The same file is used on both ends. The robot S3 remains the authority on every command.
//   request: 'G' 'C' version kind counter:u16  [session:u32 sequence:u32 operation:u8 pan:i16 tilt:i16]
//   reply:   'G' 'C' version 0x80 counter:u16  flags:u16 owner:u32 session:u32 sequence:u32
// Integers are little-endian. A lost datagram is simply replaced by the next one.
#include <stddef.h>
#include <stdint.h>

namespace controlgram {
constexpr uint16_t PORT=4210;
constexpr uint8_t VERSION=1,POLL=0,MAST=1,STATUS=0x80;
constexpr size_t POLL_SIZE=6,MAST_SIZE=19,STATUS_SIZE=20;
enum Flag:uint16_t { FRESH=1, SAFE=2, CALIBRATED=4, RATE_JOG=8, ARM_IN_PLACE=16, POSE_KNOWN=32,
                     ENABLED=64, TEST_ACTIVE=128, QUEUED=256 };

struct Request {
  uint16_t counter=0;
  uint8_t kind=POLL,operation=0;
  uint32_t session=0,sequence=0;
  int16_t pan=0,tilt=0;
};
struct Status {
  uint16_t counter=0,flags=0;
  uint32_t owner=0,session=0,sequence=0;
};

inline void put16(uint8_t *p,uint16_t v){p[0]=uint8_t(v);p[1]=uint8_t(v>>8);}
inline void put32(uint8_t *p,uint32_t v){put16(p,uint16_t(v));put16(p+2,uint16_t(v>>16));}
inline uint16_t get16(const uint8_t *p){return uint16_t(p[0]|(p[1]<<8));}
inline uint32_t get32(const uint8_t *p){return get16(p)|(uint32_t(get16(p+2))<<16);}
inline void header(uint8_t *p,uint8_t kind,uint16_t counter){p[0]='G';p[1]='C';p[2]=VERSION;p[3]=kind;put16(p+4,counter);}
inline bool headed(const uint8_t *p,size_t n){return n>=POLL_SIZE&&p[0]=='G'&&p[1]=='C'&&p[2]==VERSION;}

inline size_t encode(const Request &r,uint8_t (&out)[MAST_SIZE]){
  header(out,r.kind,r.counter);
  if(r.kind!=MAST)return POLL_SIZE;
  put32(out+6,r.session);put32(out+10,r.sequence);out[14]=r.operation;
  put16(out+15,uint16_t(r.pan));put16(out+17,uint16_t(r.tilt));return MAST_SIZE;
}
// Accepts the same command ranges as the gateway's HTTP mast endpoint (scan stays refused).
inline bool decode(const uint8_t *p,size_t n,Request &r){
  if(!headed(p,n))return false;
  r=Request();r.kind=p[3];r.counter=get16(p+4);
  if(r.kind==POLL)return n==POLL_SIZE;
  if(r.kind!=MAST||n!=MAST_SIZE)return false;
  r.session=get32(p+6);r.sequence=get32(p+10);r.operation=p[14];
  r.pan=int16_t(get16(p+15));r.tilt=int16_t(get16(p+17));
  const int pan=r.operation==9?100:450,tilt=r.operation==9?100:200;
  return r.session&&r.sequence&&r.operation<=9&&r.operation!=3&&
    r.pan>=-pan&&r.pan<=pan&&r.tilt>=-tilt&&r.tilt<=tilt;
}
inline void encode(const Status &s,uint8_t (&out)[STATUS_SIZE]){
  header(out,STATUS,s.counter);put16(out+6,s.flags);
  put32(out+8,s.owner);put32(out+12,s.session);put32(out+16,s.sequence);
}
inline bool decode(const uint8_t *p,size_t n,Status &s){
  if(!headed(p,n)||n!=STATUS_SIZE||p[3]!=STATUS)return false;
  s.counter=get16(p+4);s.flags=get16(p+6);
  s.owner=get32(p+8);s.session=get32(p+12);s.sequence=get32(p+16);return true;
}
}
