"""공간 절단 전단의 중심 모드 전진과 실제 전 공간 해로의 오차 이전.

ns-window에서 python flow_core.py 실행. 유도와 기존 증명 의존성은 flow_core.md 참조.
"""
from math import factorial
from flint import arb as A, ctx

if not __debug__:
    raise RuntimeError('assert를 켠 일반 모드에서 실행하십시오.')

N, M = 336, 64
R = N*N + 1
Q = R + 70
TICKS = (1, 2, 4, 10, 20, 40, 60, 70)


def l2(x):
    return x.log()/A.const_log2()


def widen(x, eps):
    return x + A(0, eps.abs_upper())


def show(x):
    return x.str(21)


def shift(x):
    """b_{-k}=(-1)^k b_k. x 뒤에 0을 붙여 N의 경계를 처리한다."""
    padded = x + [A(0)]
    return [x[1]] + [(padded[k+1]-x[k-1])/2 for k in range(1, N+1)]


def dot(x, y):
    return x[0]*y[0] + 2*sum(x[k]*y[k] for k in range(1, N+1))


def step(u0, v0, left, h):
    """한 시간 구간의 테일러 다항식. u=점성 0의 계수, v=점성 1차 응답."""
    u, v = u0, v0
    p, q = u, v
    last = [A(0)]*(N+1)
    power = A(1)
    for m in range(1, M+1):
        kp, kq = shift(p), shift(q)
        q = [(w-left*z-z0-(i*i+1)*x)/m
             for i, (x, w, z, z0) in enumerate(zip(p, kq, kp, last))]
        p = [z/m for z in kp]
        last = kp
        if h == 1:
            u = [a+b for a, b in zip(u, p)]
            v = [a+b for a, b in zip(v, q)]
        else:
            power *= h
            u = [a+b*power for a, b in zip(u, p)]
            v = [a+b*power for a, b in zip(v, q)]
    return u, v


def truncation(mu):
    # 71개 셀. 첫 1단위를 0.2364에서 둘로 나눈다.
    assert Q*70+1 < 2**23
    assert 2**23+2*Q*(M+1)+M*(M+1) < 2**27
    assert 2*(M+2)**2 < (M+1)**2*(M+2)
    eu = A(71)*4/factorial(M+1)
    ev = 71*(A(2)**28/factorial(M+1)+Q*eu)
    assert eu < A(2)**-293 and ev < A(2)**-267
    assert 70*(70**2+Q*2**23) < 2**47
    # 절단 밖과 안의 지수급수 차이에 대한 H¹ 상계
    tail = A(2)*(N+2)*70**(N+1)/factorial(N+1)/(1-A(70)/(N+1))
    assert tail < A(2)**-273
    assert 70*Q < 2**23 and R*2**23+70 < 2**41
    assert 70*(R*eu*2+2**41*mu) < A(2)**-254
    assert (ev+2**23*eu+eu*ev)/2 + 70*2**41*mu < A(2)**-266
    assert 70*(2*R*tail + 2**41*mu) < A(2)**-248
    assert ev+2**47*mu < A(2)**-266
    return eu, ev, tail


def transfer(mu, L, tail, eu, ev):
    # pav_transport.md의 비교장에 대한 상대에너지, 소산 및 결손을 모두 보존.
    width = A(2)**30
    area = 16*width/L
    eps = A(2)**-20
    assert 12+48*width/L+64*(width/L)**2 < 16
    assert (2+72)*4/width+24/width**2 < eps
    assert A(2).sqrt()+8/width < 2 and 72*72+1 < 80*80
    assert 4+2*80 < 2**12
    assert 71**3+3*71*70+70 < 2**20 and 27*2**24 < 2**30
    r0 = 2**12*area.sqrt()+mu*2**31
    t = A(70)
    gain = (t*t+t*(t*t+8).sqrt())/8+(t/A(8).sqrt()).asinh()+eps*t
    z = (4*area.sqrt()+t*r0)*gain.exp()
    assert z < A(2)**-240
    # 중심 상자 기저의 실제 정규화 계수 및 전 공간 에너지 행렬의 방향 차이
    projected = A(2).sqrt()*(z+2*area.sqrt()+tail+eu+mu*(70+2**23+ev))
    assert projected < A(2)**-240
    # ξ=(1,60,0) 및 반대 벡터 주위 한 변 1인 상자에 대한 절단 누출
    assert 12/A.pi() < 4 and 2*N+1 < 26**2
    assert z+2*area.sqrt()+tail+2**23*mu+52/L.sqrt() < A(2)**-240
    assert (1+124/L).sqrt() < 2
    # 기울기를 비교장으로 옮겨 얻는 독립적인 시간별 하계
    assert 2*2**31*z < A(2)**-200
    upper = (z+(2*mu*t*80**2*(1+area)).sqrt())**2
    assert upper < A(2)**-481
    return z, upper, projected


def early(mu, volume, E, te):
    """실제 해에 대한 pav_early.md의 y 포괄. [0,te]의 7단계 전체 127개 칸."""
    C = (A(2)**26*A.pi()**2*mu**3/243).sqrt()
    defect = A(2)**-3880
    count = 0
    for j in range(7):
        d = te/(1 << j)
        total = A(0)
        for k in range(1 << j):
            a = d*k
            b = d*(k+1)
            y = volume*widen(1+b*b/4, defect)
            W = -(C/(C+d.sqrt()*y))**2
            integral = widen(d+(b**3-a**3)/12, d*defect)
            D = (2*mu*volume/E)*integral
            assert D > 0 and W < 0
            total += D
            count += 1
            if j == 0:
                headline = D, W, C
        assert total.overlaps(headline[0])
    D, W, _ = headline
    assert count == 127 and -4107 < l2(D) < -4106 and -36890 < l2(-W) < -36889
    print('실제 해 [0,0.2364]의 127개 칸 D>0, W<0')
    print('전체 초기 구간 log2 D', show(l2(D)), 'log2(-W)', show(l2(-W)))
    return headline


def simulate(bits):
    ctx.prec = bits
    L = A.pi()*2**4097
    volume = (2*L)**3
    E = (1+124/L)*volume
    mu = A(2)**-4105
    te = A(591)/2500
    eu, ev, tail = truncation(mu)
    z, upper, projected = transfer(mu, L, tail, eu, ev)
    print('비트', bits, '모드 수', 2*N+1, '공간 압축 후', N+1, '시간 차수', M, flush=True)
    print('log2 시간 절단 상계 u,v 및 공간 절단 상계', *(show(l2(x)) for x in (eu, ev, tail)))
    D, W, C = early(mu, volume, E, te)
    nodes = [A(0), te] + [A(j) for j in range(1, 71)]
    u = [A(1)] + [A(0)]*N
    v = [A(0)]*(N+1)
    saved = []
    for i, (t, right) in enumerate(zip(nodes, nodes[1:]), 1):
        u, v = step(u, v, t, right-t)
        # 1차 점성항과 비점성항을 분리한 채 저장해 작은 수의 소실을 피한다.
        assert max(x.rad() for x in u+v) < A(2)**-276
        assert abs(dot(u, u)-1) < A(2)**-264
        if i != 1 and i-1 not in TICKS:
            continue
        g0 = (1 + dot(u, [(1+j*j)*x for j, x in enumerate(u)]))/2
        int0 = (right-dot(u, v))/2
        # 정확한 양의 점성 유한 모드계의 G와 시간적분
        G = widen(g0, 2*R*eu+2**41*mu)
        I = widen(int0, A(2)**-266)
        assert abs(G-1-right*right/4) < A(2)**-246
        assert abs(I-right-right**3/12) < A(2)**-246
        coefs = [widen(x, eu+2**23*mu) for x in (u[0], u[1], u[60])]
        delta = [widen(x, A(2)**-266) for x in (v[0], v[1], v[60])]
        print('t', show(right), 'b[0,1,60]', *(show(x) for x in coefs))
        print('  (b−u)/μ[0,1,60]', *(show(x) for x in delta))
        print('  G', show(G), '∫G', show(I))
        observed = [widen(x, projected) for x in coefs]
        print('  전 공간 해의 중심 상자 사인계수 [0,1,60]', *(show(x) for x in observed))
        box = widen(coefs[-1]**2/2, A(2)**-238)
        if i in (41, 61, 71):
            print('  실제 전 공간 세 번째 성분 주파수 상자 에너지/부피', show(box))
        if i == 41:
            assert A('8.57090e-15') < box < A('8.57091e-15')
        if i == 61:
            assert coefs[-1] > 0 and A('.00652676') < box < A('.00652678')
        if i == 71:
            assert coefs[-1] < 0 and A('.00771656') < box < A('.00771657')
        saved.append((G, I, *coefs, *delta, *observed, box))
        if i == 1:
            Dc = 2*mu*volume*I/E
            Wc = -(C/(C+te.sqrt()*volume*G))**2
            assert abs(D/Dc-1) < A(2)**-240
            assert abs(W/Wc-1) < A(2)**-240
        if i == 71:
            lower = 2*mu*volume/E*(I-A(2)**-246-70*A(2)**-200)
            assert lower > A(2)**-4090
            print('실제 해 [0,70] log2 C² 비교장 속도 오차 상계', show(l2(z)))
            print('log2 사인계수 이전 오차 상계', show(l2(projected)))
            print('실제 해 [0,70] log2 D 하계와 상계', show(l2(lower)), show(l2(upper)))
    assert len(saved) == 1+len(TICKS)
    return saved


if __name__ == '__main__':
    a, b = simulate(440), simulate(640)
    assert all(x.overlaps(y) for s, t in zip(a, b, strict=True) for x, y in zip(s, t, strict=True))
    print('두 정밀도의 9개 시각 108개 포괄 구간 교차 확인')
