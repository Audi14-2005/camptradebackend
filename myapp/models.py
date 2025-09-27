import numpy as np
import math
from time import time

class FunkSVD:
    def __init__(self, n_users, n_items, n_factors=32, lr=0.01, reg=0.02, n_epochs=10, seed=42):
        self.n_users = n_users
        self.n_items = n_items
        self.n_factors = n_factors
        self.lr = lr
        self.reg = reg
        self.n_epochs = n_epochs
        np.random.seed(seed)
        self.P = 0.01 * np.random.randn(n_users, n_factors)
        self.Q = 0.01 * np.random.randn(n_items, n_factors)
        self.mu = 0.0
        self.bu = np.zeros(n_users)
        self.bi = np.zeros(n_items)

    def fit(self, interactions):
        self.mu = np.mean([r for (_, _, r) in interactions])
        n = len(interactions)
        for epoch in range(1, self.n_epochs + 1):
            t0 = time()
            idxs = np.arange(n)
            np.random.shuffle(idxs)
            sse = 0.0
            for ii in idxs:
                u, i, r = interactions[ii]
                pred = self.mu + self.bu[u] + self.bi[i] + self.P[u].dot(self.Q[i])
                err = r - pred
                sse += err * err
                # gradient updates
                self.bu[u] += self.lr * (err - self.reg * self.bu[u])
                self.bi[i] += self.lr * (err - self.reg * self.bi[i])
                pu = self.P[u].copy()
                qi = self.Q[i].copy()
                self.P[u] += self.lr * (err * qi - self.reg * pu)
                self.Q[i] += self.lr * (err * pu - self.reg * qi)
            rmse = math.sqrt(sse / n)
            t1 = time()
            print(f"Epoch {epoch}/{self.n_epochs} — train RMSE: {rmse:.4f} — {t1-t0:.1f}s")
        return self

    def predict_score(self, uidx, iidx, clip=True):
        pred = self.mu + self.bu[uidx] + self.bi[iidx] + self.P[uidx].dot(self.Q[iidx])
        if clip:
            return min(5.0, max(1.0, pred))
        return pred

    def user_scores(self, uidx):
        return self.mu + self.bu[uidx] + self.bi + self.P[uidx].dot(self.Q.T)