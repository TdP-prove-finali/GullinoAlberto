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
        self._view._btnCercaBox.disabled = False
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
        self._view._txt_result.controls.clear()
        n, m = self._model.getGraphSize()
        if n == 0:
            self._view.create_alert("Creare prima il grafo.")
            return
        if self._view._ddProdotto.value is None:
            self._view.create_alert("Selezionare un prodotto di partenza.")
            return
        try:
            maxArticoli = int(self._view._txtMaxArticoli.value)
            pesoMax = int(self._view._txtPesoMax.value)
            sconto = float(self._view._txtSconto.value.replace(",", ".")) / 100
            prezzoMax = float(self._view._txtPrezzoMax.value.replace(",", "."))
            minCategorie = int(self._view._txtMinCategorie.value)
        except (ValueError, TypeError, AttributeError):
            self._view.create_alert("Compilare tutti i campi della box con valori numerici.")
            return
        if maxArticoli < 2 or minCategorie < 1 or not 0 <= sconto < 1 or pesoMax <= 0 or prezzoMax <= 0:
            self._view.create_alert("Valori non validi: almeno 2 articoli, almeno 1 categoria, "
                                    "sconto tra 0 e 99%, peso e prezzo positivi.")
            return

        idPartenza = int(self._view._ddProdotto.value)
        box, profitto = self._model.cercaBox(idPartenza, maxArticoli, pesoMax, sconto,
                                             prezzoMax, minCategorie)
        box2, profitto2 = self._model.cercaBox(idPartenza, maxArticoli, pesoMax, sconto,
                                               prezzoMax, minCategorie, conAffinita=False)

        self._view._txt_result.controls.append(ft.ResponsiveRow(
            [ft.Container(self._cardBox("Box consigliata (affinità + profitto)", box, profitto, box2),
                          col={"xs": 12, "lg": 6}),
             ft.Container(self._cardBox("Alternativa (sola marginalità)", box2, profitto2, box),
                          col={"xs": 12, "lg": 6})],
            vertical_alignment=ft.CrossAxisAlignment.START))
        confronto = self._testoConfronto(box, profitto, box2, profitto2)
        if confronto:
            self._view._txt_result.controls.append(ft.Text(confronto, italic=True))
        self._view.update_page()

    def _cardBox(self, titolo, box, profitto, altra):
        """Scheda con tabella dei prodotti e riepilogo.
        In grassetto i prodotti che non compaiono nell'altra box."""
        contenuto = [ft.Text(titolo, size=18, weight=ft.FontWeight.BOLD, color="#442A18")]
        if box is None:
            contenuto.append(ft.Text("Nessuna box rispetta i vincoli."))
        else:
            diversi = set(box) - set(altra or [])
            righe = []
            for p in box:
                stile = ft.FontWeight.BOLD if p in diversi else ft.FontWeight.NORMAL
                righe.append(ft.DataRow(cells=[
                    ft.DataCell(ft.Text(p.nome, weight=stile)),
                    ft.DataCell(ft.Text(p.categoria)),
                    ft.DataCell(ft.Text(f"{p.prezzo:.2f} €")),
                    ft.DataCell(ft.Text(f"{p.peso} g"))]))
            tabella = ft.DataTable(
                columns=[ft.DataColumn(ft.Text("Prodotto")),
                         ft.DataColumn(ft.Text("Categoria")),
                         ft.DataColumn(ft.Text("Prezzo"), numeric=True),
                         ft.DataColumn(ft.Text("Peso"), numeric=True)],
                rows=righe, column_spacing=20)
            listino = sum(p.prezzo for p in box)
            contenuto += [
                tabella,
                ft.Divider(),
                ft.Text(f"Peso totale: {sum(p.peso for p in box)} g"),
                ft.Text(f"Prezzo di listino: {listino:.2f} €  →  promozionale: "
                        f"{self._model.getPrezzoPromo(box):.2f} €"),
                ft.Text(f"Profitto stimato: {profitto:.2f} €", weight=ft.FontWeight.BOLD),
                ft.Text(f"Affinità (somma dei lift): {self._model.getAffinita(box):.2f}",
                        weight=ft.FontWeight.BOLD)]
        return ft.Card(content=ft.Container(content=ft.Column(contenuto, spacing=6), padding=15),
                       color="#FFFBF3")

    def _testoConfronto(self, box, profitto, box2, profitto2):
        if box is None or box2 is None:
            return ""
        if set(box) == set(box2):
            return "Le due ricerche trovano la stessa box: con questi vincoli affinità e profitto coincidono."
        return (f"La box consigliata rinuncia a {profitto2 - profitto:.2f} € di profitto rispetto "
                f"all'alternativa, ma ha un'affinità di {self._model.getAffinita(box):.2f} "
                f"contro {self._model.getAffinita(box2):.2f}.")
