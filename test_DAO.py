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