import flet as ft


class View(ft.UserControl):
    def __init__(self, page: ft.Page):
        super().__init__()
        # page stuff
        self._page = page
        self._page.title = "Bundle promozionali - Pasticceria artigianale"
        self._page.horizontal_alignment = 'CENTER'
        self._page.theme_mode = ft.ThemeMode.LIGHT
        self._page.theme = ft.Theme(
            color_scheme_seed="#442A18",  # marrone di labottegagullino.it
            color_scheme=ft.ColorScheme(primary="#8C3B2E", on_primary="#FFFFFF",
                                        outline_variant="#D9B36A"))
        self._page.bgcolor = "#F5ECD7"
        # controller (it is not initialized. Must be initialized in the main, after the controller is created)
        self._controller = None
        # graphical elements
        self._title = None
        self._txt_result = None

        self._ddFascia = None
        self._ddGiorno = None
        self._txtFreqMin = None
        self._txtLiftMin = None
        self._btnCreaGrafo = None
        self._btnStampaInfo = None

        self._ddProdotto = None
        self._txtMaxArticoli = None
        self._txtPesoMax = None
        self._txtSconto = None
        self._txtPrezzoMax = None
        self._txtMinCategorie = None
        self._btnCercaBox = None

    def load_interface(self):
        # title
        self._title = ft.Text("Bundle promozionali - Pasticceria artigianale",
                              color="#442A18", size=24, weight=ft.FontWeight.BOLD)
        self._page.controls.append(self._title)

        # sezione 1: analisi delle vendite congiunte
        self._ddFascia = ft.Dropdown(label="Fascia oraria")
        self._ddGiorno = ft.Dropdown(label="Tipo di giornata")
        self._txtFreqMin = ft.TextField(label="Frequenza minima", value="5")
        self._txtLiftMin = ft.TextField(label="Lift minimo", value="1,2")
        self._btnCreaGrafo = ft.ElevatedButton(text="Crea grafo",
                                               on_click=self._controller.handleCreaGrafo)
        self._btnStampaInfo = ft.ElevatedButton(text="Stampa Info",
                                                on_click=self._controller.handleStampaInfo)

        # occupa 2/12 su schermi larghi, 4/12 medi, 6/12 piccoli, tutta la riga se strettissimo
        c1 = {"xs": 12, "sm": 6, "md": 4, "xl": 2}
        row1 = ft.ResponsiveRow([ft.Container(self._ddFascia, col=c1),
                                 ft.Container(self._ddGiorno, col=c1),
                                 ft.Container(self._txtFreqMin, col=c1),
                                 ft.Container(self._txtLiftMin, col=c1),
                                 ft.Container(self._btnCreaGrafo, col=c1),
                                 ft.Container(self._btnStampaInfo, col=c1)],
                                vertical_alignment=ft.CrossAxisAlignment.CENTER)
        self._page.controls.append(self._sezione("1. Analisi delle vendite congiunte", row1))

        # sezione 2: composizione della box promozionale
        self._ddProdotto = ft.Dropdown(label="Prodotto di partenza", hint_text="Creare prima il grafo")
        self._txtMaxArticoli = ft.TextField(label="Max articoli", value="4")
        self._txtPesoMax = ft.TextField(label="Peso max (g)", value="600")
        self._txtSconto = ft.TextField(label="Sconto (%)", value="20")
        self._txtPrezzoMax = ft.TextField(label="Prezzo max (€)", value="12")
        self._txtMinCategorie = ft.TextField(label="Min categorie", value="2")
        self._btnCercaBox = ft.ElevatedButton(text="Cerca box", disabled=True,
                                              on_click=self._controller.handleCercaBox)

        # griglia da 24 colonne: il dropdown e' piu' largo dei campi numerici
        cDD = {"xs": 24, "md": 12, "xl": 5}
        cTxt = {"xs": 12, "sm": 8, "md": 6, "xl": 3}
        cBtn = {"xs": 24, "sm": 8, "md": 6, "xl": 4}
        row2 = ft.ResponsiveRow([ft.Container(self._ddProdotto, col=cDD),
                                 ft.Container(self._txtMaxArticoli, col=cTxt),
                                 ft.Container(self._txtPesoMax, col=cTxt),
                                 ft.Container(self._txtSconto, col=cTxt),
                                 ft.Container(self._txtPrezzoMax, col=cTxt),
                                 ft.Container(self._txtMinCategorie, col=cTxt),
                                 ft.Container(self._btnCercaBox, col=cBtn)],
                                columns=24,
                                vertical_alignment=ft.CrossAxisAlignment.CENTER)
        self._page.controls.append(self._sezione("2. Composizione della box promozionale", row2))

        # List View where the reply is printed
        self._txt_result = ft.ListView(expand=1, spacing=10, padding=20, auto_scroll=True)
        self._page.controls.append(self._txt_result)
        self._controller.fillDD()
        self._page.update()

    def _sezione(self, titolo, contenuto):
        """Riquadro con titolo che raggruppa i controlli di una fase"""
        return ft.Container(
            content=ft.Column([ft.Text(titolo, size=16, weight=ft.FontWeight.BOLD, color="#442A18"),
                               contenuto], spacing=10),
            padding=15,
            bgcolor="#FBF5E9",
            border=ft.border.all(1, "#D9B36A"),
            border_radius=10)

    @property
    def controller(self):
        return self._controller

    @controller.setter
    def controller(self, controller):
        self._controller = controller

    def set_controller(self, controller):
        self._controller = controller

    def create_alert(self, message):
        dlg = ft.AlertDialog(title=ft.Text(message))
        self._page.dialog = dlg
        dlg.open = True
        self._page.update()

    def update_page(self):
        self._page.update()
