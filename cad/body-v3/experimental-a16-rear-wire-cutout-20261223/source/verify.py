import json,numpy as np
q=np.load("room_notch.npz"); D=q["D"]; o=np.array([-64.,-30,-34]); s=json.load(open("short_notch.json")); bad=0
for k,(w,p) in s.items():
    p=np.array(p); t=np.linspace(0,len(p)-1,len(p)*3); P=np.array([np.interp(t,range(len(p)),p[:,i]) for i in range(3)]).T
    d=D[tuple(np.floor(P-o).astype(int).T)]; m=d.min()
    print("%-42s dia %g  least room dia %.1f %s"%(k,w,2*m,"" if 2*m>=w else "<<<")); bad+=2*m<w
print("bad",bad)
