#pragma once
// 1.4.6: one camera frame per period is sent to every viewer (handheld, gateway and camera
// pages, Petey, Android). 1.4.5 served one viewer and answered the rest with 503. The wire
// format is unchanged: HTTP/1.1 chunked multipart/x-mixed-replace, boundary gladiator-frame.
// A viewer that cannot take a frame within sendTimeoutMs is dropped so it cannot hold the
// others back for longer than that.
#include <lwip/sockets.h>
extern SemaphoreHandle_t cameraMutex; // Defined in CameraControl.h.
namespace videostream {
constexpr int maxViewers=3,port=81;
constexpr uint32_t sendTimeoutMs=1500;
std::atomic<uint8_t> viewers{0};
int listener=-1;
int clients[maxViewers]={-1,-1,-1};
bool firstChunk[maxViewers]={};
bool sendAll(int fd,const void *data,size_t n){
  const uint8_t *p=static_cast<const uint8_t *>(data);
  while(n){int w=send(fd,p,n,0);if(w<=0)return false;p+=w;n-=w;}
  return true;
}
void reply(int fd,const char *status,const char *body){
  char b[200];int n=snprintf(b,sizeof(b),"HTTP/1.1 %s\r\nContent-Type: text/plain\r\nCache-Control: no-store\r\nConnection: close\r\nContent-Length: %u\r\n\r\n%s",status,unsigned(strlen(body)),body);
  sendAll(fd,b,n);
}
void closeClient(int i){if(clients[i]>=0){shutdown(clients[i],SHUT_RDWR);close(clients[i]);clients[i]=-1;}}
// Reads the request head for up to 1 s and admits only GET /stream.
bool admit(int fd,bool full){
  int flags=fcntl(fd,F_GETFL,0);fcntl(fd,F_SETFL,flags&~O_NONBLOCK);
  timeval rx{1,0};setsockopt(fd,SOL_SOCKET,SO_RCVTIMEO,&rx,sizeof(rx));
  timeval tx{long(sendTimeoutMs/1000),long((sendTimeoutMs%1000)*1000)};setsockopt(fd,SOL_SOCKET,SO_SNDTIMEO,&tx,sizeof(tx));
  int one=1;setsockopt(fd,IPPROTO_TCP,TCP_NODELAY,&one,sizeof(one));
  char head[512];size_t used=0;
  while(used<sizeof(head)-1){int n=recv(fd,head+used,sizeof(head)-1-used,0);if(n<=0)break;used+=n;head[used]=0;if(strstr(head,"\r\n\r\n"))break;}
  head[used]=0;
  if(strncmp(head,"GET /stream",11)||(head[11]!=' '&&head[11]!='?')){reply(fd,"404 Not Found","Video is at /stream");return false;}
  if(otaUpdating){reply(fd,"503 Service Unavailable","Firmware update in progress");return false;}
  if(!cameraReady){reply(fd,"503 Service Unavailable","Camera unavailable");return false;}
  if(full){reply(fd,"503 Service Unavailable","Viewer limit reached (3)");return false;}
  constexpr char ok[]="HTTP/1.1 200 OK\r\nContent-Type: multipart/x-mixed-replace;boundary=gladiator-frame\r\n"
    "Transfer-Encoding: chunked\r\nCache-Control: no-store\r\nAccess-Control-Allow-Origin: *\r\nConnection: close\r\n\r\n";
  return sendAll(fd,ok,sizeof(ok)-1);
}
void streamTask(void *){
  for(;;){
    sockaddr_in from;socklen_t length=sizeof(from);int fd;
    while((fd=accept(listener,reinterpret_cast<sockaddr *>(&from),&length))>=0){
      int slot=-1;for(int i=0;i<maxViewers;++i)if(clients[i]<0){slot=i;break;}
      if(admit(fd,slot<0)){clients[slot]=fd;firstChunk[slot]=true;}else close(fd);
      length=sizeof(from);
    }
    const bool usable=cameraReady&&!otaUpdating&&(WiFi.status()==WL_CONNECTED||recoveryActive);
    int count=0;for(int i=0;i<maxViewers;++i){if(!usable)closeClient(i);count+=clients[i]>=0;}
    viewers=count;streaming=count>0;
    if(!count){vTaskDelay(pdMS_TO_TICKS(20));continue;}
    const uint32_t start=millis();
    xSemaphoreTake(cameraMutex,portMAX_DELAY);camera_fb_t *fb=esp_camera_fb_get();xSemaphoreGive(cameraMutex);
    if(!fb){++streamErrors;vTaskDelay(pdMS_TO_TICKS(20));continue;}
    char part[128];const int partLength=snprintf(part,sizeof(part),"\r\n--gladiator-frame\r\nContent-Type: image/jpeg\r\nContent-Length: %u\r\n\r\n",unsigned(fb->len));
    bool sent=false;
    for(int i=0;i<maxViewers;++i){
      if(clients[i]<0)continue;
      // One HTTP chunk per frame. The previous chunk's closing CRLF leads this prefix so each
      // frame costs two sends: the prefix and the JPEG.
      char prefix[160];const int n=snprintf(prefix,sizeof(prefix),"%s%x\r\n%s",firstChunk[i]?"":"\r\n",unsigned(partLength+fb->len),part);
      if(sendAll(clients[i],prefix,n)&&sendAll(clients[i],fb->buf,fb->len)){firstChunk[i]=false;sent=true;}
      else{++streamErrors;closeClient(i);}
    }
    esp_camera_fb_return(fb);
    if(sent)++frames;
    const uint32_t period=1000/std::max<uint8_t>(1,streamMaxFps.load()),elapsed=millis()-start;
    vTaskDelay(pdMS_TO_TICKS(elapsed<period?period-elapsed:1));
  }
}
bool start(){
  listener=socket(AF_INET,SOCK_STREAM,IPPROTO_TCP);if(listener<0)return false;
  int one=1;setsockopt(listener,SOL_SOCKET,SO_REUSEADDR,&one,sizeof(one));
  sockaddr_in at={};at.sin_family=AF_INET;at.sin_port=htons(port);at.sin_addr.s_addr=htonl(INADDR_ANY);
  if(bind(listener,reinterpret_cast<sockaddr *>(&at),sizeof(at))||listen(listener,4)){close(listener);listener=-1;return false;}
  fcntl(listener,F_SETFL,fcntl(listener,F_GETFL,0)|O_NONBLOCK);
  return xTaskCreate(streamTask,"video",6144,nullptr,5,nullptr)==pdPASS; // Same priority as the 1.4.5 stream httpd task.
}
}
