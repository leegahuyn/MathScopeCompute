"""Synthetic scalar-system oracle; no examples here claim to solve Navier-Stokes.

The finite-time model is y=1/sqrt(tau-t), E=4 sqrt(tau-t), Z=y^2/E,
A=2 Z, mu=c=1. It saturates all three differential inequalities in (1).
The global model is y=exp(-t), E=2 exp(-t), Z=y/2, A=0.
Both models have an explicit limit of G, lifespan, and exact R test.
"""
from collections import Counter
from flint import arb as F,ctx
from decision_guard import checked as decide,Evidence,PASS,OPEN,REG,BLOW

def run(bits):
    ctx.prec=bits
    result=Counter()
    for tick in range(9):
        tau=F(tick)
        y=lambda t:1/(tau-t).sqrt() if tick else (-t).exp()
        energy=lambda t:4*(tau-t).sqrt() if tick else 2*(-t).exp()
        E=energy(F(0))
        production=F(2 if tick else 0)
        for start in range(1,7):
            s=F(start)
            entry=(not tick or tau>s)
            for length in range(1,5):
                h=F(length)
                T=s+h
                regular=(not tick or tau>T)
                blown=entry and not regular
                expected=REG if regular else BLOW if blown else OPEN
                G=(T+1/(y(T)+1/h.sqrt())**2) if regular else tau
                for entered in (False,True):
                    u=s if entered and entry else F(0)
                    for use_end in (False,True):
                        clock=dict(clock_lo=G,clock_hi=G) if use_end else {}
                        for use_aux in (False,True):
                            aux=dict(y_min=y(s),y_max=y(s),loss_max=E-energy(s),production_ratio=production) if use_aux and entry else {}
                            for loose in (False,True):
                                cap=F(64) if loose else y(u)
                                d=decide(s,h,F(1),E,F(1),Evidence(u,cap,**clock,**aux))
                                assert d.status==expected or d.status==OPEN
                                if d.entry_test==PASS: assert entry
                                if d.regular_test==PASS: assert regular
                                if d.blowup_test==PASS: assert blown
                                if d.actual_R_lt_1!='UNKNOWN':
                                    # finite case R^2=h/(tau-s), exact comparison
                                    assert entry
                                    lt=(tau>T) if tick else (h.sqrt()*y(s)<1)
                                    assert (d.actual_R_lt_1=='YES')==lt
                                if use_end:
                                    assert d.status==expected
                                    if not entry: assert d.reason=='STOPPED_BY_START'
                                result[(expected,d.status)]+=1
    print('bits',bits,'trials',sum(result.values()),'counts',result)
for bits in (300,600,1200): run(bits)
