// Etiqueta Tag&Go — esqueleto do firmware com os LEDs do semáforo (plano, seção 7)
//
// Situação                                              LED
// Sem Wi-Fi ou sem resposta do servidor há mais de 3 s  Amarelo piscando
// livre                                                 Verde piscando devagar
// travada                                               Vermelho fixo
// paga (liberando)                                      Amarelo fixo
// liberada                                              Verde fixo

#include <WiFi.h>
#include <HTTPClient.h>
#include <ArduinoJson.h>
#include <ESP32Servo.h>

// ---------- Configuração ----------
const char* WIFI_REDE    = "NomeDoHotspot";
const char* WIFI_SENHA   = "senha";
const char* SERVIDOR_URL = "http://192.168.0.99:5000";  // igual ao URL_BASE do config.py
const char* TAG_ID       = "TAG-01";
const char* TAG_CHAVE    = "troque-esta-chave";         // igual ao config.py
const int   INTERVALO_MS = 1000;                        // consulta a cada 1 s
const int   TIMEOUT_MS   = 3000;                        // tempo máximo de cada requisição

// ---------- Pinos ----------
const int PINO_SERVO    = 13;
const int PINO_CHAVE    = 27;
const int LED_VERMELHO  = 26;
const int LED_AMARELO   = 33;
const int LED_VERDE     = 25;

// ---------- LEDs ----------
const unsigned long SEM_RESPOSTA_MS   = 3000;  // depois disso, amarelo piscando
const unsigned long PISCA_RAPIDO_MS   = 250;   // amarelo piscando (sem conexão)
const unsigned long PISCA_DEVAGAR_MS  = 1000;  // verde piscando (livre)

String estadoAtual = "";              // último estado que o servidor mandou
unsigned long ultimaRespostaOk = 0;   // millis() da última resposta 200

// Acende só as cores pedidas (as outras apagam)
void acender(bool vermelho, bool amarelo, bool verde) {
  digitalWrite(LED_VERMELHO, vermelho ? HIGH : LOW);
  digitalWrite(LED_AMARELO,  amarelo  ? HIGH : LOW);
  digitalWrite(LED_VERDE,    verde    ? HIGH : LOW);
}

// true/false alternando a cada "periodoMs" (para piscar sem usar delay)
bool fasePisca(unsigned long periodoMs) {
  return (millis() / periodoMs) % 2 == 0;
}

// Decide a cor a partir da conexão e do estado. Chamar em toda volta do loop.
void atualizarLeds() {
  bool semConexao = WiFi.status() != WL_CONNECTED
                 || ultimaRespostaOk == 0
                 || millis() - ultimaRespostaOk > SEM_RESPOSTA_MS;

  if (semConexao)                     acender(false, fasePisca(PISCA_RAPIDO_MS), false);
  else if (estadoAtual == "livre")    acender(false, false, fasePisca(PISCA_DEVAGAR_MS));
  else if (estadoAtual == "travada")  acender(true,  false, false);
  else if (estadoAtual == "paga")     acender(false, true,  false);
  else if (estadoAtual == "liberada") acender(false, false, true);
  else                                acender(false, fasePisca(PISCA_RAPIDO_MS), false); // estado desconhecido
}

// ---------- Resto do firmware (igual ao esqueleto anterior) ----------
Servo servo;
int ultimoComando = -1;               // -1 = ainda não executou nenhum
unsigned long ultimoSync = 0;

void setup() {
  Serial.begin(115200);
  pinMode(PINO_CHAVE, INPUT);
  pinMode(LED_VERMELHO, OUTPUT);
  pinMode(LED_AMARELO,  OUTPUT);
  pinMode(LED_VERDE,    OUTPUT);

  WiFi.begin(WIFI_REDE, WIFI_SENHA);
  while (WiFi.status() != WL_CONNECTED) {
    atualizarLeds();                  // amarelo piscando enquanto conecta
    delay(20);
  }
  WiFi.setSleep(false);
  Serial.println("Wi-Fi conectado");
}

void fazerSync() {
  bool pinoPresente = digitalRead(PINO_CHAVE) == HIGH;  // conferir HIGH/LOW na montagem

  JsonDocument pedido;
  pedido["pino_presente"] = pinoPresente;
  if (ultimoComando < 0) pedido["ultimo_comando_executado"] = nullptr;
  else                   pedido["ultimo_comando_executado"] = ultimoComando;
  String corpo;
  serializeJson(pedido, corpo);

  HTTPClient http;
  http.setTimeout(TIMEOUT_MS);
  http.begin(String(SERVIDOR_URL) + "/api/esp/" + TAG_ID + "/sync");
  http.addHeader("Content-Type", "application/json");
  http.addHeader("X-Tag-Key", TAG_CHAVE);
  int codigo = http.POST(corpo);

  if (codigo == 200) {
    JsonDocument resp;
    deserializeJson(resp, http.getString());
    ultimaRespostaOk = millis();
    estadoAtual = resp["estado"] | "";   // guarda o estado para os LEDs
    Serial.println("sync ok, estado: " + estadoAtual);

    if (!resp["comando"].isNull() && resp["comando"]["acao"] == "liberar") {
      int id = resp["comando"]["id"];
      if (id != ultimoComando) {
        Serial.printf("liberando (comando %d)\n", id);
        servo.attach(PINO_SERVO); servo.write(90); delay(2000);
        servo.write(0);           delay(400);      servo.detach();
        ultimoComando = id;
      }
    }
  } else {
    Serial.printf("sync falhou, codigo %d\n", codigo);
  }
  http.end();
}

void loop() {
  static unsigned long ultimaReconexao = 0;
  if (WiFi.status() != WL_CONNECTED) {
    if (millis() - ultimaReconexao > 5000) {   // tenta reconectar a cada 5 s, não a cada volta
      ultimaReconexao = millis();
      WiFi.reconnect();
    }
  } else if (millis() - ultimoSync >= INTERVALO_MS) {
    ultimoSync = millis();
    fazerSync();
  }
  atualizarLeds();                    // roda sempre, por isso o pisca funciona
  delay(20);
}
