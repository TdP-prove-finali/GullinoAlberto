'''
from database.DAO import DAO
print(DAO.getNumTransazioni(None, None))
print(len(DAO.getFrequenzeProdotti(None, None)))
coppie = DAO.getCoppie(None, None)
print(len(coppie), sum(n for _, _, n in coppie))
print(DAO.getNumTransazioni("morning", None))

from model.model import Model
m = Model()
m.buildGraph(5, 1.2)
print(m.getGraphSize())
print([(u.nome, v.nome, round(l, 2)) for u, v, l, f in m.getTopArchi(3)])
'''
from model.model import Model
m = Model()
m.buildGraph(5, 1.2)
idMedialuna = next(p.id for p in m.getNodi() if p.nome == "Medialuna")
for aff in (True, False):
    box, profitto = m.cercaBox(idMedialuna, 4, 600, 0.2, 12, 2, conAffinita=aff)
    print([p.nome for p in box], round(profitto, 2), round(m.getAffinita(box), 2))