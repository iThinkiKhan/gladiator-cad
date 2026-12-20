// Host checks for the operator control datagrams (shared/ControlDatagram.h).
#include "../shared/ControlDatagram.h"
#include <cassert>
#include <cstdio>
#include <cstring>
using namespace controlgram;
int main(){
  Request jog;jog.kind=MAST;jog.counter=0x0102;jog.operation=9;jog.session=0xA1B2C3D4;jog.sequence=7;jog.pan=-100;jog.tilt=55;
  uint8_t out[MAST_SIZE];
  const uint8_t wire[]={'G','C',1,1,2,1,0xD4,0xC3,0xB2,0xA1,7,0,0,0,9,0x9C,0xFF,55,0};
  assert(encode(jog,out)==MAST_SIZE&&!memcmp(out,wire,sizeof(wire)));
  Request back;assert(decode(out,MAST_SIZE,back));
  assert(back.counter==0x0102&&back.session==jog.session&&back.sequence==7&&back.pan==-100&&back.tilt==55);
  assert(!decode(out,MAST_SIZE-1,back));
  auto rejects=[](Request r){uint8_t b[MAST_SIZE];Request x;const size_t n=encode(r,b);return !decode(b,n,x);};
  Request bad=jog;bad.pan=101;assert(rejects(bad));
  bad=jog;bad.operation=3;assert(rejects(bad));
  bad=jog;bad.operation=10;assert(rejects(bad));
  bad=jog;bad.session=0;assert(rejects(bad));
  bad=jog;bad.sequence=0;assert(rejects(bad));
  bad=jog;bad.kind=5;assert(rejects(bad));
  Request enable=jog;enable.operation=7;enable.pan=1;enable.tilt=0;assert(!rejects(enable));
  Request poll;poll.counter=9;assert(encode(poll,out)==POLL_SIZE&&decode(out,POLL_SIZE,back)&&back.kind==POLL&&back.counter==9);
  out[0]='X';assert(!decode(out,POLL_SIZE,back));
  Status s;s.counter=9;s.flags=FRESH|SAFE|ENABLED;s.owner=11;s.session=22;s.sequence=33;
  uint8_t reply[STATUS_SIZE];encode(s,reply);Status got;
  assert(decode(reply,STATUS_SIZE,got)&&got.flags==s.flags&&got.owner==11&&got.session==22&&got.sequence==33&&got.counter==9);
  assert(!decode(reply,STATUS_SIZE-1,got));
  puts("Control datagrams passed: layout, ranges, scan refusal, status round trip.");
}
