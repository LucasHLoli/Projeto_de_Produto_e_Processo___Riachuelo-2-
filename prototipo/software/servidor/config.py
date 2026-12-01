"""
Tudo o que muda de um lugar para outro fica aqui (plano, seção 6).

No dia da apresentação: ligar o hotspot, ver o IP do notebook com `ipconfig`
(linha "Endereço IPv4" do adaptador Wi-Fi) e atualizar o URL_BASE.
O mesmo endereço vai no SERVIDOR_URL do firmware e no QR impresso (seção 9).
"""

# Endereço do notebook na rede, usado para montar o QR
URL_BASE = "http://10.205.172.240:5000"

# A etiqueta fica "online" se o ESP32 conversou com o servidor há até este tempo
LIMITE_ONLINE_S = 5

# Chave de cada etiqueta. A mesma chave vai no TAG_CHAVE do firmware
CHAVES_ETIQUETAS = {
    "TAG-01": "troque-esta-chave",
}
