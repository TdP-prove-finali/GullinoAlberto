import networkx as nx
from database.DAO import DAO


class Model:
    def __init__(self):
        self._graph = nx.Graph()
        self._numTransazioni = 0

    def buildGraph(self, freqMin, liftMin, fascia=None, giorno=None):
        self._graph.clear()
        self._numTransazioni = DAO.getNumTransazioni(fascia, giorno)
        if self._numTransazioni == 0:
            return

        prodotti = {p.id: p for p in DAO.getProdottiVendibili()}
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