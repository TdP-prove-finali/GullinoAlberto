import networkx as nx
from database.DAO import DAO


class Model:
    def __init__(self):
        self._graph = nx.Graph()
        self._numTransazioni = 0
        self._idMap = {}

    def buildGraph(self, freqMin, liftMin, fascia=None, giorno=None):
        self._graph.clear()
        self._numTransazioni = DAO.getNumTransazioni(fascia, giorno)
        if self._numTransazioni == 0:
            return

        prodotti = {p.id: p for p in DAO.getProdottiVendibili()}
        self._idMap = prodotti
        freq = DAO.getFrequenzeProdotti(fascia, giorno)
        for idP in freq:
            self._graph.add_node(prodotti[idP])

        coppie = DAO.getCoppie(fascia, giorno)
        S = sum(freq.values())               # posti prodotto totali
        P = sum(n for _, _, n in coppie)     # posti coppia totali
        if P == 0:
            return

        for id1, id2, n in coppie:
            if n < freqMin:
                continue
            attese = 2 * P * freq[id1] * freq[id2] / S ** 2
            lift = n / attese
            if lift >= liftMin:
                self._graph.add_edge(prodotti[id1], prodotti[id2], weight=lift, freq=n)

    def getNumTransazioni(self):
        return self._numTransazioni

    def getGraphSize(self):
        return self._graph.number_of_nodes(), self._graph.number_of_edges()

    def getNodi(self):
        return sorted(self._graph.nodes, key=lambda p: p.nome)

    def getComponenti(self):
        comps = [c for c in nx.connected_components(self._graph) if len(c) > 1]
        comps.sort(key=lambda c: -len(c))
        return [sorted(c, key=lambda p: p.nome) for c in comps]

    def getNumIsolati(self):
        return sum(1 for n in self._graph.nodes if self._graph.degree(n) == 0)

    def getTopGrado(self, k=5):
        return sorted(self._graph.degree, key=lambda x: (-x[1], x[0].nome))[:k]

    def getTopGradoPesato(self, k=5):
        return sorted(self._graph.degree(weight="weight"), key=lambda x: (-x[1], x[0].nome))[:k]

    def getTopArchi(self, k=5):
        archi = [(u, v, d["weight"], d["freq"]) for u, v, d in self._graph.edges(data=True)]
        archi.sort(key=lambda x: (-x[2], x[0].nome))
        return archi[:k]

    def getFasce(self):
        return DAO.getFasce()

    def getTipiGiorno(self):
        return DAO.getTipiGiorno()

    # ------------------------------------------------------------------
    # Ricerca della box promozionale (backtracking)
    # ------------------------------------------------------------------
    def getCandidati(self, partenza, k):
        """I k prodotti piu' vicini alla partenza nel grafo (distanza in archi),
        a parita' di distanza quelli con grado pesato maggiore."""
        dist = nx.single_source_shortest_path_length(self._graph, partenza)
        altri = [p for p in dist if p != partenza]
        altri.sort(key=lambda p: (dist[p], -self._graph.degree(p, weight="weight"), p.nome))
        return altri[:k]

    def cercaBox(self, idPartenza, maxArticoli, pesoMax, sconto, prezzoMax, minCategorie,
                 numCandidati=12, conAffinita=True):
        """Restituisce (box, profitto), oppure (None, 0) se non esiste una box ammissibile.
        sconto e' una frazione (0.2 = 20%). Con conAffinita=False ignora il vincolo
        di collegamento (confronto con la sola marginalita')."""
        partenza = self._idMap[idPartenza]
        self._candidati = self.getCandidati(partenza, numCandidati)
        self._maxArticoli = maxArticoli
        self._pesoMax = pesoMax
        self._fattore = 1 - sconto
        self._prezzoMax = prezzoMax
        self._minCategorie = minCategorie
        self._conAffinita = conAffinita

        self._best = None
        self._bestScore = None
        self._visti = set()
        self._ricorsione([partenza], partenza.peso, partenza.prezzo)
        if self._best is None:
            return None, 0
        return self._best, self.getProfitto(self._best)

    def _ricorsione(self, parziale, peso, listino):
        chiave = frozenset(parziale)
        if chiave in self._visti:          # combinazione gia' esplorata in un altro ordine
            return
        self._visti.add(chiave)

        # valuta la soluzione corrente
        if len(parziale) >= 2 and len({p.categoria for p in parziale}) >= self._minCategorie:
            score = (round(self.getProfitto(parziale), 2), self.getAffinita(parziale),
                     sum(p.priorita for p in parziale))
            if self._bestScore is None or score > self._bestScore:
                self._bestScore = score
                self._best = list(parziale)

        if len(parziale) == self._maxArticoli:
            return

        for c in self._candidati:
            if c in parziale:
                continue
            # pruning: peso e prezzo possono solo crescere aggiungendo prodotti
            if peso + c.peso > self._pesoMax:
                continue
            if (listino + c.prezzo) * self._fattore > self._prezzoMax:
                continue
            # affinita': il nuovo prodotto deve essere collegato ad almeno uno gia' scelto
            if self._conAffinita and not any(self._graph.has_edge(c, p) for p in parziale):
                continue
            parziale.append(c)
            self._ricorsione(parziale, peso + c.peso, listino + c.prezzo)
            parziale.pop()

    def getPrezzoPromo(self, box):
        return sum(p.prezzo for p in box) * self._fattore

    def getProfitto(self, box):
        return self.getPrezzoPromo(box) - sum(p.costo for p in box)

    def getAffinita(self, box):
        """Somma dei lift degli archi tra i prodotti della box"""
        return sum(self._graph[u][v]["weight"] for i, u in enumerate(box) for v in box[i + 1:]
                   if self._graph.has_edge(u, v))