import numpy as np
for agg in ("CN3703_300k","LM2596_150k"):
    z=np.load(f"spec_{agg}.npz")
    c0=z["receiver_v|/CHG_TEMP"]; f0={"CN3703_300k":300e3,"LM2596_150k":150e3}[agg]; ff=f0*np.arange(1,len(c0)+1)
    t=np.linspace(0,1/f0,30000,endpoint=False)
    E=np.exp(2j*np.pi*np.outer(t,ff))
    pk=lambda c: np.max(np.abs((E@c).real))
    for net,cases in (("/CHG_TEMP",[("RT1=10k (25C)",10e3),("RT1=4,2k (49C)",4.2e3)]),("/BMS_VM",[("R33=220k",220e3)])):
        c=z["receiver_v|"+net]; p0=pk(c)
        print(" ",net,"dinh khong tu %.2f mV"%(p0*1e3))
        for lab,R in cases:
            for C,esl,esr in ((1e-9,0.6e-9,0.1),(10e-9,0.7e-9,0.05),(100e-9,0.8e-9,0.02)):
                Zc=esr+1j*2*np.pi*ff*esl+1/(1j*2*np.pi*ff*C); H=Zc/(Zc+R); p=pk(c*H)
                print("    %-15s C=%5gnF tau=%8.3f ms -> %.4f mV (giam %.0f dB)"%(lab,C*1e9,R*C*1e3,p*1e3,20*np.log10(p0/p)))
