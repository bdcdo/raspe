"""Os objetos públicos do raspe: um módulo por órgão ou fonte.

O nome do módulo é o que ``raspe.scraper()`` recebe: ``raspe.scraper("camara")`` devolve o
:class:`raspe.orgao.Orgao` definido em ``raspe/orgaos/camara.py``. Não há registro à parte: criar o
módulo já expõe o órgão, e pôr nele um método marcado com ``@coleta`` já expõe a coleta.
"""
