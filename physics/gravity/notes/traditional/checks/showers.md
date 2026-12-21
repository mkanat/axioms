# Charged particles over a long flight

> **[Traditional physics and experiments](../README.md)** · The bound uses a
> dispersion relation and air-shower observations.

[Results](../present/cosmic_steps.md) ·
[Primary sources](../verification.md#charged-particles-and-the-tick)

## Loss of energy

Write $a=NS$ and $u=x^2+\mu^2$. For the low branch of the proposed recurrence,

$$
E^2=u+\frac{u^2}{12a^2}+\cdots,\qquad
1-\frac{c^2}{v^2}=\frac{u^2/(4a^2)-\mu^2}{x^2}.
$$

Evaluate the right side directly. Subtracting two nearly equal machine numbers
would erase the result. Strictly $E(0)=2a\arcsin(\mu/(2a))$. Replacing $\mu$ by
the measured rest energy in the examples introduces a fractional correction of
order $(\mu/a)^2$, negligible beside binding. The high-momentum quartic
coefficient is $1/(12N^2)$ with $S$ as the suppression scale. Substituting it in
the [soft threshold](https://arxiv.org/abs/1101.2903) gives $x^2\simeq 2\mu NS$.

For the emission calculation assume the leading
[soft power spectrum](https://arxiv.org/abs/0709.4478) of a charge $Ze$. Use
photon energy $w$ and $v\simeq c$. Integration gives

$$
-\frac{dE}{dL}\simeq
\frac{\alpha Z^2}{2\hbar c}\,(w_2^2-w_1^2)
\left(1-\frac{c^2}{v^2}\right)
$$

in this band alone. At $x=139$ EeV with $A=238$, $N=1$ the last factor is
$2.98\times10^{-17}$. For 0.5 to 1 GeV, $w/E$ is below $10^{-11}$, the photon
dispersion correction is of order $(w/S)^2$, and the transverse photon momentum
times $c$ is at most about 6 eV here. We assume a propagating soft photon,
negligible recoil corrections, and at least the coupling of a unit charge in the
band. The band is a choice for a conservative estimate. It isn't part of the
Rule.

Above threshold the factor increases with $x$ on this branch. Expand it as
$x^2/(4a^2)+\mu^2/(2a^2)-\mu^2(1-\mu^2/(4a^2))/x^2$. Thus the distance to lose
half the energy starting at $2E_0$ is at most $E_0$ divided by the loss per
length at $E_0$ within the approximation. For $E_0=139$ EeV the script gives
0.01089 pc. For a 7.94 EeV proton the same calculation gives 0.20 pc. Close
enough to the threshold the estimate diverges. The distance argument applies to
particles well above it.

This calculation is conditional on the emission model. We have no derivation of
the charge current or its form factor from Similarity.
[Anselmi and Taiuti](https://arxiv.org/abs/1101.2019) discuss rapid losses and
composite particles in a specific field theory. The
[gravitational radiation test](https://arxiv.org/abs/1508.07007) has different
assumptions about the radiation speed, channel and parton energy. We have used
the electromagnetic channel only.

If the second difference is retained, a particle arriving from far away without
such losses would require approximately

$$
\frac{\tau}{t_{\mathrm{P}}}\le
\frac{2\mu N S_{\mathrm{P}}}{x^2+\mu^2},
\qquad S_{\mathrm{P}}=\frac{\hbar}{t_{\mathrm{P}}} .
$$

For example, at 139 EeV the right side is about 0.282 for $A=238$, $N=1$.
Keeping the strength fixed then requires $\chi\gtrsim12.6$. Changing $\chi$ to
that value would be a new choice of strength per source. The bound disappears
for the [additive step](../present/grouping_a_step.md).

## Run the check

Use Python 3 with NumPy. We used Python 3.13 and NumPy 2.5.5. Run the two blocks
together. Energies are in eV except where indicated. The input scales come from
[CODATA](https://arxiv.org/abs/2409.03787).

```python
import math
import numpy as np

S = 1.220890e28       # eV for the conditional choice tau = t_P
mp = 938.27208943e6   # proton rest term in eV
hc = 197.3269804e-9   # hbar c, eV m
alpha = 1/137.035999177
eev = 1.e18
pc = 3.0856775814913673e16    # metres
p0 = math.sqrt(2*mp*S - mp*mp)/eev

def test(E, A, N):
    x = E*eev
    mu = A*mp
    a = N*S
    threshold = math.sqrt(2*mu*a - mu**2)
    sine2 = ((x*x+mu*mu)**2/(4*a*a)-mu*mu)/x**2
    # Assumed power in the 0.5 to 1 GeV band and charge magnitude e.
    power = alpha/2 * (1.e18-0.25e18)*sine2/hc   # eV per metre
    length = x/power/pc if power>0 else math.inf
    return threshold/eev, sine2, length

def minimum_parts(E,A):
    mu = mp*A
    return ((E*eev)**2+mu**2)/(2*mu*S)

for E in (139,244):
    for A in (1,4,14,56,238):
        print(E,A, 'N=1',test(E,A,1), 'N=A', test(E,A,A),
              'Nmin',minimum_parts(E,A))
for E in (5,6.3,7.94,10,12.6,19.5,25.1,31.6,40,98):
    print(E, 'proton',test(E,1,1)[2], 'helium',test(E,4,4)[2])
```

## Air showers

Make a directory `data` and download two files there.

1. Save the
   [surface detector mass moments](https://www.auger.org/document-centre-public?task=download.send&id=6072&catid=78&m=0)
   as `augerSD.dat`. These data are © Pierre Auger Collaboration 2025,
   [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). See A. Abdul
   Halim et al. (Pierre Auger Collaboration),
   [PRL 134, 021001](https://doi.org/10.1103/PhysRevLett.134.021001) and
   [PRD 111, 022003](https://doi.org/10.1103/PhysRevD.111.022003). The
   [figure](../../figures/air_showers.svg) transforms the energy and mass axes,
   shows statistical errors and adds two threshold curves. The figure is
   available under the same license.
2. Keep the original name of the
   [Phase I fluorescence data](https://zenodo.org/records/18024023/files/xmaxAugerPhaseI2026v1.0.zip?download=1).
   See A. Abdul Halim et al. (Pierre Auger Collaboration),
   [PRD 114, 043016](https://doi.org/10.1103/n616-15v5) and the
   [release](https://doi.org/10.5281/zenodo.18024023). The file header and
   agreement of the counts and mean log energies with all twenty rows of
   `xmaxMoments.txt` identify the first column of `xmaxEvents.txt` as
   $\log_{10}(E/\mathrm{eV})$.

We use the SD rows for EPOS-LHC and Sibyll 2.3d. The third model gives
unphysical negative mass variances throughout. The fluorescence models are
EPOS-LHC R and Sibyll 2.3e. A few variance estimates can be negative even for
these models. We use only their first moments in the inequality. The horizontal
and vertical shifts are stress tests on the published moments, with no refitting
of the showers. The energy decrease uses the 14% scale uncertainty in the
fluorescence paper. These shifts do not define joint confidence intervals.
Reconstructed energies need not be the true energies. The inequality applies to
the latter.

The last column of the stress test prints the smallest exponent $q$ allowed by
the mean inequality if $N=A^q$. This is a way of reading the bound, without
fitting a new force law.

For the fluorescence fits, the simplex prior on the fractions of protons,
helium, nitrogen and iron is uniform. The prior probabilities of a proton
fraction below 1% and a combined proton and helium fraction below 1% are 2.97%
and 0.0298% respectively. In the 7.94–10 EeV bin, even scanning the released
shifts in shower depth, the lowest fifth percentiles for the proton fraction are
2.22% and 0.32%. This scan moves only the stated depth scale. The draws come
from fitted chains and aren't independent detection trials. The published fit
quality also depends on the shower model. For example in that same bin the
nominal goodness-of-fit fractions are 0.1994 and 0.0006. A poor fit weakens the
inference from its mass fractions.

```python
from zipfile import ZipFile
from io import BytesIO
from pathlib import Path
import hashlib

def dataset(name, digest):
    data = Path('data',name).read_bytes()
    assert hashlib.sha256(data).hexdigest()==digest
    return BytesIO(data)

sd = np.loadtxt(dataset('augerSD.dat',
    'a9e9c1764a2a776911d5f3f7d864a9a1782f9d55181bd7dd0ce4d5699cd69a92'))
fd = ZipFile(dataset('xmaxAugerPhaseI2026v1.0.zip',
    '639063d307fd2383dc714fb119c5925979b4aad56080f767ab6ee19e4aa727fe'))
def fluor(name):
    return np.loadtxt(BytesIO(fd.read('lnA_'+name+'.txt')))[:,[0,1,3,6,2]]

series = (sd[0:15,[0,1,2,4,5]], sd[15:30,[0,1,2,4,5]],
          fluor('eposLHCR'),fluor('sibyll23e'))
for name, data in zip(('SD EPOS','SD Sibyll','FD EPOS','FD Sibyll'),series):
    lg,mean,se,sys_up,var = data.T
    energy = 10**(lg-18)
    cost = np.log(energy/p0)
    print(name)
    for i in (-2,-1):
        print('E, measured lnA, p=2 and 1 thresholds, min N, min N/A',
              energy[i], mean[i], 2*cost[i], cost[i],
              np.exp(2*cost[i]-mean[i]),np.exp(2*(cost[i]-mean[i])))
    for scale,sig in ((1,0),(.86,1),(.86,3)):
        top = mean+(sys_up if sig else 0)+sig*se
        need = cost+np.log(scale)
        print('scale,stat, positive excesses whole/shared, maximum gap whole/shared, min exponent',
              scale,sig, (2*need>top).sum(),(need>top).sum(),
              (2*need-top).max(), (need-top).max(), (2*need/top-1).max())

# Compare light fractions with the positive support already in the prior.
# The atmosphere-based fits are conditional on four representative species.
draws = ZipFile(BytesIO(fd.read('composition_samples.zip')))
scan = ZipFile(BytesIO(fd.read('composition_samples_syst.zip')))
def fractions(z,fn,cols):
    lines = z.read(fn).splitlines()
    nums = np.loadtxt(lines[lines.index(b'f_p f_He f_N f_Fe')+1:])/100
    assert nums.shape==(10000,4) and abs(nums.sum(1)-1).max()<.00021
    return nums[:,:cols].sum(1)

for i in range(188,197):
    a,b = (i, i+1 if i<196 else 210)
    group = str(a)+'-'+str(b)
    # compare f_p or f_p+f_He only for bins wholly above that threshold
    # after the stated 14% decrease of the nominal energy scale
    cols = 2 if .86*10**(i/10-18)>4*p0 else 1
    for model in ('eposlhcr','sibyll23e'):
        fn = next(fn for fn in draws.namelist() if group in fn and model in fn)
        base = fractions(draws,fn,cols)
        shifted = [fractions(scan,f,cols) for f in scan.namelist()
                   if group in f and model in f and f.endswith('txt')]
        summary = np.quantile([base]+shifted,[.05,.5,.95],axis=1)
        print(group,model,len(shifted),cols,'q05/50/95',summary[:,0].round(4),
              'min q05 and q50',summary[:2].min(1).round(4),
              'fraction below 1 percent',np.mean(base<.01))

# Audit the high energy tail directly in the event list, using its own header.
lg,xmax = np.loadtxt(BytesIO(fd.read('xmaxEvents.txt'))).T
moments = np.loadtxt(BytesIO(fd.read('xmaxMoments.txt')))
print('total',len(lg),'highest',10**(lg.max()-18))
for i,lo,hi,average,n,*_ in moments:
    sel = (lg>=lo)&(lg<hi)
    if abs(lg[sel].mean()-average)>.0006 or sel.sum()!=n:
        print('check row',i,sel.sum(),n,lg[sel].mean(),average)
for boundary in (1,4,14,56):
    print('counts exceeding threshold at scales 1 and 0.86 for A',boundary,
          [(scale*10**(lg-18) > boundary*p0).sum() for scale in (1,.86)])
print('prior mass for a one-percent interval',1-.99**3, 3*.01**2-2*.01**3)
```
