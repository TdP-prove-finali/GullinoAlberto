import flet as ft


class Controller:
    def __init__(self, view, model):
        # the view, with the graphical elements of the UI
        self._view = view
        # the model, which implements the logic of the program and holds the data
        self._model = model

    def fillDD(self):
        self._view._ddFascia.options.append(ft.dropdown.Option("Tutte"))
        for f in self._model.getFasce():
            self._view._ddFascia.options.append(ft.dropdown.Option(f))
        self._view._ddFascia.value = "Tutte"

        self._view._ddGiorno.options.append(ft.dropdown.Option("Tutti"))
        for g in self._model.getTipiGiorno():
            self._view._ddGiorno.options.append(ft.dropdown.Option(g))
        self._view._ddGiorno.value = "Tutti"

    def handleCreaGrafo(self, e):
        self._view._txt_result.controls.clear()
        try:
            freqMin = int(self._view._txtFreqMin.value)
            liftMin = float(self._view._txtLiftMin.value.replace(",", "."))
        except (ValueError, TypeError, AttributeError):
            self._view.create_alert("Inserire una frequenza minima intera e un lift minimo numerico.")
            return

        fascia = self._view._ddFascia.value
        fascia = None if fascia in (None, "Tutte") else fascia
        giorno = self._view._ddGiorno.value
        giorno = None if giorno in (None, "Tutti") else giorno

        self._model.buildGraph(freqMin, liftMin, fascia, giorno)

        if self._model.getNumTransazioni() == 0:
            self._view._txt_result.controls.append(ft.Text("Nessuna transazione con questi filtri."))
            self._view.update_page()
            return

        n, m = self._model.getGraphSize()
        self._view._txt_result.controls.append(ft.Text("Grafo creato correttamente."))
        self._view._txt_result.controls.append(
            ft.Text(f"Transazioni analizzate: {self._model.getNumTransazioni()}"))
        self._view._txt_result.controls.append(ft.Text(f"Numero di vertici: {n}"))
        self._view._txt_result.controls.append(ft.Text(f"Numero di archi: {m}"))

        # il dropdown del prodotto di partenza usa i nodi del grafo
        self._view._ddProdotto.options.clear()
        self._view._ddProdotto.value = None
        for p in self._model.getNodi():
            self._view._ddProdotto.options.append(ft.dropdown.Option(key=str(p.id), text=p.nome))
        self._view.update_page()

    def handleStampaInfo(self, e):
        self._view._txt_result.controls.clear()
        n, m = self._model.getGraphSize()
        if n == 0:
            self._view.create_alert("Creare prima il grafo.")
            return

        add = self._view._txt_result.controls.append
        add(ft.Text(f"Vertici: {n} | archi: {m} | prodotti senza associazioni: {self._model.getNumIsolati()}"))

        comps = self._model.getComponenti()
        add(ft.Text(f"Componenti connesse (con almeno 2 prodotti): {len(comps)}"))
        for i, c in enumerate(comps, start=1):
            add(ft.Text(f"  {i}) {len(c)} prodotti: " + ", ".join(p.nome for p in c)))

        add(ft.Text("Prodotti con più associazioni (grado):"))
        for p, g in self._model.getTopGrado():
            add(ft.Text(f"  {p.nome}: {g}"))

        add(ft.Text("Prodotti più rilevanti per cross-selling (grado pesato = somma dei lift):"))
        for p, w in self._model.getTopGradoPesato():
            add(ft.Text(f"  {p.nome}: {w:.2f}"))

        add(ft.Text("Coppie con lift più alto:"))
        for u, v, lift, freq in self._model.getTopArchi():
            add(ft.Text(f"  {u.nome} - {v.nome}: lift {lift:.2f}, acquistati insieme {freq} volte"))
        self._view.update_page()

    def handleCercaBox(self, e):
        pass
