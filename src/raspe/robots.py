"""Leitura do ``robots.txt``, para as fontes em que o usuário escolhe o site.

O ``urllib.robotparser`` do Python não entende o ``*`` no meio do caminho e fica com a primeira regra que
casa, não com a mais específica. Com ele, ``Allow: /*/oai`` seguido de ``Disallow: /`` vedaria o que o site libera.
"""

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class RegrasRobots:
    """As regras do grupo ``User-agent: *`` de um ``robots.txt`` (RFC 9309).

    Atributos:
        regras: Pares (caminho da regra, se ela libera).
        pausa: O ``Crawl-delay`` do grupo, em segundos; 0 sem ele.
    """

    regras: tuple[tuple[str, bool], ...] = ()
    pausa: float = 0

    @classmethod
    def ler(cls, texto: str) -> "RegrasRobots":
        """Lê o ``robots.txt`` e junta os grupos que valem para todos os robôs.

        Args:
            texto: Conteúdo do arquivo; o que não for regra é ignorado.

        Returns:
            RegrasRobots: As regras; sem nenhuma, tudo é liberado.
        """
        regras: list[tuple[str, bool]] = []
        pausa = 0.0
        vale_para_todos = lendo_agentes = False
        for linha in texto.lstrip("\ufeff").splitlines():
            campo, _, valor = (parte.strip() for parte in linha.split("#", 1)[0].partition(":"))
            campo = campo.lower()
            if campo == "user-agent":
                # Agentes em linhas seguidas dividem o grupo; depois de uma regra, começa outro.
                vale_para_todos = valor == "*" or (lendo_agentes and vale_para_todos)
                lendo_agentes = True
            elif campo in ("allow", "disallow", "crawl-delay"):
                lendo_agentes = False
                if not vale_para_todos or not valor:
                    continue
                if campo != "crawl-delay":
                    regras.append((valor, campo == "allow"))
                elif re.fullmatch(r"\d+(\.\d+)?", valor):
                    pausa = max(pausa, float(valor))
        return cls(tuple(regras), pausa)

    def permite(self, alvo: str) -> bool:
        """Diz se o endereço pode ser pedido: vale a regra mais longa que casa e, no empate, a que libera.

        Args:
            alvo: Caminho do endereço, com a query.

        Returns:
            bool: True também quando nenhuma regra casa.
        """
        casam = [(len(caminho), libera) for caminho, libera in self.regras if _casa(caminho, alvo)]
        return max(casam)[1] if casam else True


def _casa(caminho: str, alvo: str) -> bool:
    """``*`` casa qualquer trecho, e ``$`` no fim da regra é o fim do endereço."""
    fim = "$" if caminho.endswith("$") else ""
    padrao = re.escape(caminho.removesuffix("$")).replace(r"\*", ".*")
    return re.match(padrao + fim, alvo) is not None
