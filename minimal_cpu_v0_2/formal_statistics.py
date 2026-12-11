import math
import numpy as np


def intervals(values,clusters,family_size=0,replicates=10000,seed=20261205):
    assert len(values)==len(clusters)>0 and all(math.isfinite(v) for v in values)
    groups={s:[i for i,c in enumerate(clusters) if c==s] for s in sorted(set(clusters))}
    sums=np.array([sum(values[i] for i in ii) for ii in groups.values()]);ns=np.array([len(ii) for ii in groups.values()])
    draws=np.random.default_rng(seed).integers(0,len(groups),size=(replicates,len(groups)))
    means=sums[draws].sum(axis=1)/ns[draws].sum(axis=1)
    result={'difference':float(np.mean(values)),'ci95':np.quantile(means,[.025,.975]).tolist(),'items':len(values),'source_clusters':len(groups),'family_size':family_size}
    if family_size:
        alpha=.05/family_size
        result.update(family_target_confidence=1-alpha,ci_family_target=np.quantile(means,[alpha/2,1-alpha/2]).tolist())
    return result
