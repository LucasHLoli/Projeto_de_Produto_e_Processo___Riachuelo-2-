// Tag&Go – teste de bancada (sem Wi-Fi). Confere ligações, LEDs, chave e servo
// antes de juntar com o firmware do servidor (prototipo/3-software/plano-desenvolvimento.md).
//
// Placa: "ESP32 Dev Module". Biblioteca: ESP32Servo (Gerenciador de Bibliotecas).
// Monitor Serial a 115200. Comandos: t = travar, l = liberar, s = estado.
//
// Ligações (tabela completa em prototipo/1-produto/PT-500_controle_e_energia/LIGACOES.md):
//   Servo MG90S  sinal GPIO 13 (laranja S), 5 V (vermelho V), GND (marrom G)
//   Chave        OUT -> GPIO 27 (S), GND -> G.  VCC NÃO LIGA (usa pull-up interno: o pino nunca recebe 5 V)
//   Semáforo     R -> 26, Y -> 33, G -> 25, GND -> G
//   Capacitor    1000 uF: + no V e − no G da coluna do GPIO 12 (segura o pico do servo)
//   Alimentação  power bank -> micro-USB do EXPANSOR (não do ESP32). Jumper do expansor em 5 V.

#include <ESP32Servo.h>

// ----- escolha a versão -----
#define VERSAO_A 1          // 1 = garra com dentes (lingueta), 0 = garra com o pino da etiqueta de loja + ímãs

const int PINO_SERVO = 13;
const int PINO_CHAVE = 27;
const int LED_R = 26, LED_Y = 33, LED_G = 25;

#if VERSAO_A
// v4: servo MG90S deitado. Monte o braço V4-6 com o servo em 90° e o pino para CIMA (vertical).
// 't' tem que levar o pino na direção do gancho (para o lado da zona do expansor). Se for ao contrário, troque 65 e 115.
const int ANG_TRAVA = 65;   // 90 - 25: lingueta 2 mm dentro do entalhe do gancho
const int ANG_SOLTA = 115;  // 90 + 25: lingueta recuada 4,65 mm
#else
const int ANG_TRAVA = 90;   // repouso: ímãs longe da etiqueta (prender o braço com o servo em 90°)
const int ANG_SOLTA = 0;    // ímãs embaixo da embreagem. Se girar para o lado errado, use 180
#endif

// Medir no Monitor Serial e ajustar: com pull-up, a chave apertada costuma dar LOW.
const int NIVEL_APERTADA = LOW;

Servo servo;
bool travada = false;

void leds(bool r, bool y, bool g) {
  digitalWrite(LED_R, r); digitalWrite(LED_Y, y); digitalWrite(LED_G, g);
}

void moverServo(int ang) {
  servo.attach(PINO_SERVO, 500, 2400);
  servo.write(ang);
  delay(600);
  servo.detach();            // sem sinal o servo não esquenta; a lingueta fica parada pelo atrito das engrenagens
}

bool garraFechada() {
  int a = digitalRead(PINO_CHAVE);
  delay(50);
  return a == digitalRead(PINO_CHAVE) && a == NIVEL_APERTADA;
}

void travar()  { moverServo(ANG_TRAVA); travada = true;  leds(1, 0, 0); Serial.println("TRAVADA"); }
void liberar() { moverServo(ANG_SOLTA); travada = false; leds(0, 0, 1); Serial.println("LIBERADA"); }

void setup() {
  Serial.begin(115200);
  pinMode(LED_R, OUTPUT); pinMode(LED_Y, OUTPUT); pinMode(LED_G, OUTPUT);
  pinMode(PINO_CHAVE, INPUT_PULLUP);
  // teste dos LEDs
  leds(1, 0, 0); delay(400); leds(0, 1, 0); delay(400); leds(0, 0, 1); delay(400);
#if VERSAO_A
  moverServo(ANG_SOLTA);     // começa destravada
#else
  moverServo(ANG_TRAVA);     // B: ímãs longe; quem trava é a embreagem da etiqueta
#endif
  leds(0, 1, 0);
  Serial.println("Pronto. t = travar, l = liberar, s = estado");
}

bool fechadaAntes = false;

void loop() {
  bool fechada = garraFechada();
#if VERSAO_A
  // A: a garra fechou -> trava sozinha. Abriu depois de liberar -> volta ao amarelo.
  // Espera 0,5 s com a chave apertada: a chave pode clicar com o gancho ainda ~2 mm acima do fim, e travar ali
  // faz a lingueta bater no lábio do entalhe (fica "travada" sem estar).
  if (fechada && !fechadaAntes && !travada) {
    delay(500);
    if (garraFechada()) travar(); else fechada = false;
  }
  if (!fechada && fechadaAntes && !travada) leds(0, 1, 0);
#else
  // B: o pino entrou e o gancho apertou a chave -> vermelho. Abriu depois de pagar -> ímãs voltam e amarelo.
  if (fechada && !fechadaAntes && !travada) { travada = true; leds(1, 0, 0); Serial.println("PRESA"); }
  if (!fechada && fechadaAntes && !travada) { moverServo(ANG_TRAVA); leds(0, 1, 0); }
#endif
  if (fechada != fechadaAntes) { Serial.print("chave: "); Serial.println(fechada ? "apertada" : "solta"); }
  fechadaAntes = fechada;

  if (Serial.available()) {
    char c = Serial.read();
    if (c == 't') travar();
    if (c == 'l') liberar();
    if (c == 's') { Serial.print(travada ? "travada" : "livre"); Serial.print(", chave "); Serial.println(fechada ? "apertada" : "solta"); }
  }
  delay(20);
}
