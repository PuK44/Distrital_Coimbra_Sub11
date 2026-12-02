from datetime import date, timedelta

import pandas as pd

class Equipa:
    def __init__(self, id_num: int, nome: str):
        self.id_num = id_num
        self.nome = nome

    def to_dict(self):
        return {"id_num": self.id_num, "nome": self.nome}

    @classmethod
    def from_dict(cls, data):
        return cls(data["id_num"], data["nome"])


class Jogo:
    def __init__(self, jornada: int, equipa_casa: int, equipa_fora: int, golo_casa: int = 0, golo_fora: int = 0, realizado: bool = False,
                 adiado: bool = False, data_adiamento: str = None, nao_realizado: bool = False):
        self.jornada = jornada
        self.equipa_casa = equipa_casa
        self.equipa_fora = equipa_fora
        self.golo_casa = golo_casa
        self.golo_fora = golo_fora
        self.realizado = realizado
        self.adiado = adiado                    # jogo adiado com data marcada
        self.data_adiamento = data_adiamento    # data ISO "AAAA-MM-DD" (só quando adiado)
        self.nao_realizado = nao_realizado      # não se realizou na data prevista, ainda sem nova data

    def limpar_adiamento(self):
        """Apaga o estado de adiamento / não realizado (jogo resolvido ou reposto)."""
        self.adiado = False
        self.data_adiamento = None
        self.nao_realizado = False

    def definir_resultado(self, golo_casa: int, golo_fora: int):
        self.golo_casa = golo_casa
        self.golo_fora = golo_fora
        self.realizado = True
        self.limpar_adiamento()

    def repor_por_jogar(self):
        self.realizado = False
        self.golo_casa = 0
        self.golo_fora = 0
        self.limpar_adiamento()

    def adiar(self, data_iso: str):
        self.realizado = False
        self.golo_casa = 0
        self.golo_fora = 0
        self.adiado = True
        self.data_adiamento = data_iso
        self.nao_realizado = False

    def marcar_nao_realizado(self):
        self.realizado = False
        self.golo_casa = 0
        self.golo_fora = 0
        self.adiado = False
        self.data_adiamento = None
        self.nao_realizado = True

    def data_adiamento_date(self):
        try:
            return date.fromisoformat(self.data_adiamento) if self.data_adiamento else None
        except ValueError:
            return None

    def to_dict(self):
        d = {
            "jornada": self.jornada,
            "equipa_casa": self.equipa_casa,
            "equipa_fora": self.equipa_fora,
            "golo_casa": self.golo_casa,
            "golo_fora": self.golo_fora,
            "realizado": self.realizado
        }
        # Só grava o estado de adiamento enquanto existir (jogo resolvido = apagado)
        if self.adiado:
            d["adiado"] = True
            d["data_adiamento"] = self.data_adiamento
        if self.nao_realizado:
            d["nao_realizado"] = True
        return d

    @classmethod
    def from_dict(cls, data):
        return cls(
            jornada=data["jornada"],
            equipa_casa=data["equipa_casa"],
            equipa_fora=data["equipa_fora"],
            golo_casa=data.get("golo_casa", 0),
            golo_fora=data.get("golo_fora", 0),
            realizado=data.get("realizado", False),
            adiado=data.get("adiado", False),
            data_adiamento=data.get("data_adiamento"),
            nao_realizado=data.get("nao_realizado", False)
        )


class Serie:
    def __init__(self, nome: str):
        self.nome = nome
        self.equipas = {}  # {int_id: Equipa}
        self.jogos = []     # list[Jogo]

    def adicionar_equipa(self, id_num: int, nome: str):
        self.equipas[id_num] = Equipa(id_num, nome)

    def adicionar_jogo(self, jornada: int, equipa_casa: int, equipa_fora: int) -> Jogo:
        j = Jogo(jornada, equipa_casa, equipa_fora)
        self.jogos.append(j)
        return j

    def jogos_em_falta(self):
        """Jogos sem resultado de jornadas já em curso/passadas. Inclui sempre os adiados
        e os marcados como não realizados (são jogos por realizar)."""
        realizadas = [j.jornada for j in self.jogos if j.realizado]
        ref = max(realizadas) if realizadas else 0
        em_falta = [
            j for j in self.jogos
            if not j.realizado and (j.jornada <= ref or j.adiado or j.nao_realizado)
        ]
        return sorted(em_falta, key=lambda j: (j.jornada, j.equipa_casa))

    def _confronto_direto(self, ids):
        """Ordena equipas empatadas em pontos pelo confronto direto (mini-classificação só com os
        jogos realizados entre elas). Devolve uma lista de blocos por ordem; um bloco com mais de
        uma equipa é um empate que o confronto direto não resolve."""
        if len(ids) == 1:
            return [list(ids)]
        pts = {i: 0 for i in ids}
        for j in self.jogos:
            if j.realizado and j.equipa_casa in pts and j.equipa_fora in pts:
                if j.golo_casa > j.golo_fora:
                    pts[j.equipa_casa] += 3
                elif j.golo_casa < j.golo_fora:
                    pts[j.equipa_fora] += 3
                else:
                    pts[j.equipa_casa] += 1
                    pts[j.equipa_fora] += 1
        valores = sorted(set(pts.values()), reverse=True)
        if len(valores) == 1:
            return [list(ids)]            # sem progresso: empate por resolver
        blocos = []
        for v in valores:
            blocos.extend(self._confronto_direto([i for i in ids if pts[i] == v]))
        return blocos

    def ordenar_blocos(self):
        """Classificação como lista de blocos: pontos, depois confronto direto.
        Equipas no mesmo bloco continuam empatadas (empate por resolver)."""
        pontos = {num: 0 for num in self.equipas}
        for j in self.jogos:
            if j.realizado and j.equipa_casa in pontos and j.equipa_fora in pontos:
                if j.golo_casa > j.golo_fora:
                    pontos[j.equipa_casa] += 3
                elif j.golo_casa < j.golo_fora:
                    pontos[j.equipa_fora] += 3
                else:
                    pontos[j.equipa_casa] += 1
                    pontos[j.equipa_fora] += 1
        blocos = []
        for v in sorted(set(pontos.values()), reverse=True):
            blocos.extend(self._confronto_direto(sorted(n for n in pontos if pontos[n] == v)))
        return blocos

    def obter_classificacao(self) -> pd.DataFrame:
        classif = {}
        for num, eq in self.equipas.items():
            classif[num] = {
                "Equipa": eq.nome,
                "Pts": 0,
                "J": 0,
                "V": 0,
                "E": 0,
                "D": 0
            }

        for j in self.jogos:
            if j.realizado and j.equipa_casa in classif and j.equipa_fora in classif:
                c = classif[j.equipa_casa]
                f = classif[j.equipa_fora]

                c["J"] += 1
                f["J"] += 1

                if j.golo_casa > j.golo_fora:
                    c["Pts"] += 3
                    c["V"] += 1
                    f["D"] += 1
                elif j.golo_casa < j.golo_fora:
                    f["Pts"] += 3
                    f["V"] += 1
                    c["D"] += 1
                else:
                    c["Pts"] += 1
                    f["Pts"] += 1
                    c["E"] += 1
                    f["E"] += 1

        # Ordem: pontos, confronto direto; dentro de um empate por resolver, V, J e nome (só para apresentação)
        linhas = []
        for bloco in self.ordenar_blocos():
            linhas.extend(sorted((classif[n] for n in bloco), key=lambda r: (-r["V"], r["J"], r["Equipa"])))
        return pd.DataFrame(linhas)

    def to_dict(self):
        return {
            "nome": self.nome,
            "equipas": {str(k): v.to_dict() for k, v in self.equipas.items()},
            "jogos": [j.to_dict() for j in self.jogos]
        }

    @classmethod
    def from_dict(cls, data):
        s = cls(data["nome"])
        for k, v in data.get("equipas", {}).items():
            s.equipas[int(k)] = Equipa.from_dict(v)
        for j_data in data.get("jogos", []):
            s.jogos.append(Jogo.from_dict(j_data))
        return s


class GestorCampeonato:
    def __init__(self):
        self.series = {}                      # {str: Serie}
        self.fichas_lousanense = {}           # {str(jornada): dict_ficha}
        self.jogadores_extra_lousanense = []  # list[dict] e.g. [{"nome": "Manuel", "posicao": "Sub10"}]

    def to_dict(self):
        return {
            "series": {k: v.to_dict() for k, v in self.series.items()},
            "fichas_lousanense": self.fichas_lousanense,
            "jogadores_extra_lousanense": getattr(self, "jogadores_extra_lousanense", [])
        }

    @classmethod
    def from_dict(cls, data):
        gc = cls()
        for k, v in data.get("series", {}).items():
            gc.series[k] = Serie.from_dict(v)
        gc.fichas_lousanense = data.get("fichas_lousanense", {})
        gc.jogadores_extra_lousanense = data.get("jogadores_extra_lousanense", [])
        return gc