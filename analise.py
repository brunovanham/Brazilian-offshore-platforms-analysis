# -*- coding: utf-8 -*-
import pandas as pd, numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score, adjusted_rand_score
from sklearn.decomposition import PCA
from scipy.cluster.hierarchy import dendrogram, linkage
from scipy.spatial.distance import squareform

dados = [
    ("TechnipFMC",9.0,85,1,1,1,1,0,0,16,2),("Subsea7",6.8,100,0,1,0,0,1,0,36,2),
    ("Saipem",13.0,50,0,1,0,0,1,1,20,1),("SLB (OneSubsea)",36.0,10,1,0,0,0,1,1,0,2),
    ("Baker Hughes",27.5,15,1,0,1,0,0,1,0,2),("Aker Solutions",4.5,60,1,0,0,1,0,0,0,1),
    ("Oceaneering",2.7,70,0,0,0,1,1,0,5,2),("McDermott",3.0,40,0,1,0,0,0,0,10,1),
    ("NOV",8.8,20,1,0,1,0,0,1,0,1),("Halliburton",23.0,5,1,0,0,0,0,1,0,1),
    ("Prysmian",18.0,15,0,0,0,1,0,0,4,0),("Nexans",8.0,20,0,0,0,1,0,0,3,0),
    ("DOF Group",2.0,100,0,1,0,0,1,0,50,2),("Helix Energy",1.3,100,0,0,0,0,1,1,10,1),
    ("Innovex (Dril-Quip)",1.0,60,1,0,0,0,0,1,0,1),
]
cols = ["empresa","receita_usdbi","pct_subsea","sps","surf_inst","flex","cabos","servicos","pocos","frota","brasil"]
df = pd.DataFrame(dados, columns=cols)
df["receita_subsea_est"] = df["receita_usdbi"]*df["pct_subsea"]/100
df["n_segmentos"] = df[["sps","surf_inst","flex","cabos","servicos","pocos"]].sum(axis=1)
features = ["receita_subsea_est","pct_subsea","n_segmentos","frota","brasil","sps","surf_inst","cabos","servicos"]
X = StandardScaler().fit_transform(df[features].values)

# escolha do k
ks = range(2,8); inercia=[]; sil=[]
for k in ks:
    km = KMeans(n_clusters=k, n_init=20, random_state=42).fit(X)
    inercia.append(km.inertia_); sil.append(silhouette_score(X, km.labels_))
K = list(ks)[int(np.argmax(sil))]
fig, ax = plt.subplots(1,2, figsize=(11,4))
ax[0].plot(list(ks), inercia, "o-"); ax[0].set_title("Cotovelo (inércia)"); ax[0].set_xlabel("k")
ax[1].plot(list(ks), sil, "o-", color="green"); ax[1].set_title("Silhueta"); ax[1].set_xlabel("k")
plt.tight_layout(); plt.savefig("images/01_escolha_k.png", dpi=150, bbox_inches="tight"); plt.close()

# kmeans + pca
km = KMeans(n_clusters=K, n_init=50, random_state=42).fit(X)
df["cluster"] = km.labels_
pca = PCA(2); XY = pca.fit_transform(X); df["pc1"], df["pc2"] = XY[:,0], XY[:,1]
plt.figure(figsize=(11,7))
cores = plt.cm.tab10(np.linspace(0,1,K))
for c in range(K):
    s = df[df.cluster==c]
    plt.scatter(s.pc1, s.pc2, s=s.receita_subsea_est*40+80, color=cores[c], alpha=.75, label=f"Cluster {c}")
for _, r in df.iterrows():
    plt.annotate(r.empresa, (r.pc1, r.pc2), fontsize=9, xytext=(6,4), textcoords="offset points")
v = pca.explained_variance_ratio_
plt.xlabel(f"PC1 ({v[0]:.0%})"); plt.ylabel(f"PC2 ({v[1]:.0%})")
plt.title(f"Top 15 subsea — {K} grupos estratégicos (bolha = receita subsea est.)")
plt.legend(); plt.grid(alpha=.3)
plt.savefig("images/02_clusters_pca.png", dpi=150, bbox_inches="tight"); plt.close()

# dendrograma ward
Z = linkage(X, method="ward")
plt.figure(figsize=(12,5))
dendrogram(Z, labels=df.empresa.values, leaf_rotation=75, leaf_font_size=10)
plt.title("Quem compete com quem (Ward)"); plt.ylabel("distância")
plt.tight_layout(); plt.savefig("images/03_dendrograma_ward.png", dpi=150, bbox_inches="tight"); plt.close()

# LOFO
labels_base = df.cluster.values
lofo = {}
for fr in features:
    fs = [f for f in features if f != fr]
    Xs = StandardScaler().fit_transform(df[fs].values)
    lofo[fr] = adjusted_rand_score(labels_base, KMeans(n_clusters=K, n_init=50, random_state=42).fit_predict(Xs))

# monte carlo
rng = np.random.default_rng(42); N=300; est = np.zeros(len(df))
for _ in range(N):
    dp = df.copy()
    for c in ["pct_subsea","frota"]:
        dp[c] = dp[c]*rng.uniform(.8,1.2,len(dp))
    dp["receita_subsea_est"] = dp["receita_usdbi"]*dp["pct_subsea"]/100
    Xp = StandardScaler().fit_transform(dp[features].values)
    lab = KMeans(n_clusters=K, n_init=10).fit_predict(Xp)
    for i in range(len(df)):
        mo = set(np.where(labels_base==labels_base[i])[0])-{i}
        ma = set(np.where(lab==lab[i])[0])-{i}
        est[i] += len(mo&ma)/max(len(mo|ma),1) if (mo or ma) else 1
df["estabilidade_pct"] = (est/N*100).round(0)

# gower
cont = ["receita_subsea_est","pct_subsea","n_segmentos","frota","brasil"]
binv = ["sps","surf_inst","cabos","servicos"]
n = len(df); D = np.zeros((n,n)); amp = {c:(df[c].max()-df[c].min()) or 1 for c in cont}
for i in range(n):
    for j in range(i+1,n):
        dc = [abs(df[c].iloc[i]-df[c].iloc[j])/amp[c] for c in cont]
        db = [int(df[b].iloc[i]!=df[b].iloc[j]) for b in binv]
        D[i,j] = D[j,i] = np.mean(dc+db)
Zg = linkage(squareform(D), method="average")
plt.figure(figsize=(12,5))
dendrogram(Zg, labels=df.empresa.values, leaf_rotation=75, leaf_font_size=10)
plt.title("Dendrograma com distância de Gower (validação cruzada de método)")
plt.ylabel("distância de Gower")
plt.tight_layout(); plt.savefig("images/04_dendrograma_gower.png", dpi=150, bbox_inches="tight"); plt.close()

df.drop(columns=["pc1","pc2"]).to_csv("data/top15_subsea_clusters.csv", index=False)

# relatorio
print(f"K escolhido: {K} | silhueta: {max(sil):.3f}")
for c in sorted(df.cluster.unique()):
    print(f"Cluster {c}: " + ", ".join(df[df.cluster==c].empresa))
print(f"LOFO ARI médio: {np.mean(list(lofo.values())):.2f} (mín {min(lofo.values()):.2f} em '{min(lofo,key=lofo.get)}')")
print(f"Estabilidade Monte Carlo média: {df.estabilidade_pct.mean():.1f}%")
print("Mais estáveis:", ", ".join(df.sort_values('estabilidade_pct',ascending=False).head(5).empresa))
print("Fronteiriças:", ", ".join(df.sort_values('estabilidade_pct').head(3).empresa))
