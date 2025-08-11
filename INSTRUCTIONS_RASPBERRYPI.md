# Guide de Déploiement de Piratebox-reborn sur Raspberry Pi

Ce guide vous explique comment configurer un Raspberry Pi pour qu'il agisse comme un point d'accès Wi-Fi (hotspot) et exécute l'application Piratebox-reborn.

## Prérequis

*   Un Raspberry Pi (modèle 3, 4, 5 ou Zero 2 W recommandé) avec une interface Wi-Fi.
*   Une carte SD avec Raspberry Pi OS Lite (64-bit) fraîchement installée.
*   Un accès au terminal du Raspberry Pi (via SSH ou clavier/écran).
*   Le Raspberry Pi est connecté à internet via un câble Ethernet pour l'installation initiale.

---

## Étape 1 : Installation des Dépendances Système

Mettez à jour votre système et installez les paquets nécessaires pour le point d'accès, ainsi que Docker pour exécuter notre application.

```bash
# Mettre à jour le système
sudo apt update && sudo apt upgrade -y

# Installer les paquets pour le point d'accès et Docker
sudo apt install -y hostapd dnsmasq docker-ce docker-compose-plugin
```

## Étape 2 : Configuration du Point d'Accès Wi-Fi

Nous allons assigner une adresse IP statique à l'interface Wi-Fi (`wlan0`) et configurer les services `hostapd` et `dnsmasq`.

**1. Configurer l'IP statique pour `wlan0`**

Ouvrez le fichier de configuration `dhcpcd`:
```bash
sudo nano /etc/dhcpcd.conf
```

Ajoutez les lignes suivantes à la **fin** du fichier. Cela désactive la gestion de `wlan0` par `dhcpcd` pour que nous puissions lui donner une IP statique.
```conf
interface wlan0
    static ip_address=192.168.4.1/24
    nohook wpa_supplicant
```

**2. Configurer `hostapd` (le service de hotspot)**

Créez et éditez le fichier de configuration de `hostapd`:
```bash
sudo nano /etc/hostapd/hostapd.conf
```

Ajoutez le contenu suivant. Personnalisez `ssid` (le nom de votre réseau Wi-Fi) et `wpa_passphrase` (le mot de passe).

```conf
interface=wlan0
driver=nl80211
hw_mode=g
channel=7
wmm_enabled=0
macaddr_acl=0
auth_algs=1
ignore_broadcast_ssid=0
wpa=2
wpa_key_mgmt=WPA-PSK
wpa_pairwise=TKIP
rsn_pairwise=CCMP

# Personnalisez ces deux lignes
ssid=Piratebox-reborn
wpa_passphrase=partagezmoi
```

Indiquez au système où trouver ce fichier de configuration :
```bash
sudo nano /etc/default/hostapd
```
Trouvez la ligne `#DAEMON_CONF=""` et modifiez-la pour qu'elle ressemble à ceci :
```
DAEMON_CONF="/etc/hostapd/hostapd.conf"
```

**3. Configurer `dnsmasq` (le serveur DHCP/DNS)**

Renommez le fichier de configuration original et créez-en un nouveau :
```bash
sudo mv /etc/dnsmasq.conf /etc/dnsmasq.conf.orig
sudo nano /etc/dnsmasq.conf
```

Ajoutez le contenu suivant. Cela configure un serveur DHCP et un DNS qui redirigera tous les domaines vers notre portail.
```conf
interface=wlan0
dhcp-range=192.168.4.2,192.168.4.20,255.255.255.0,24h
# Redirige toutes les requêtes DNS vers l'IP du Pi. C'est la clé du portail captif.
address=/#/192.168.4.1
```

**4. Configurer le Pare-feu pour la Redirection (Portail Captif)**

Pour que le portail soit vraiment "captif", nous devons intercepter tout le trafic web et le rediriger vers notre application.

```bash
# Redirige tout le trafic du port 80 (HTTP) vers notre application sur le port 8080
sudo iptables -t nat -A PREROUTING -i wlan0 -p tcp --dport 80 -j REDIRECT --to-port 8080

# (Optionnel mais recommandé) Redirige aussi le trafic HTTPS vers notre application
sudo iptables -t nat -A PREROUTING -i wlan0 -p tcp --dport 443 -j REDIRECT --to-port 8080
```

Pour que ces règles de pare-feu persistent après un redémarrage, nous installons `iptables-persistent`.
```bash
sudo apt install -y iptables-persistent
# Durant l'installation, une fenêtre s'ouvrira. Acceptez de sauvegarder les règles actuelles (pour IPv4 et IPv6).
```

**5. Activer et Démarrer les services**

Redémarrez le Raspberry Pi pour appliquer toutes les modifications réseau.
```bash
sudo systemctl reboot
```
Après le redémarrage, les services devraient être actifs.

---

## Étape 3 : Déploiement de Piratebox-reborn

Maintenant que le Raspberry Pi est un point d'accès Wi-Fi, nous pouvons lancer l'application.

**1. Cloner le projet**
```bash
git clone https://github.com/votre_nom/piratebox-reborn.git
cd piratebox-reborn
```
*(Remplacez l'URL par l'URL du dépôt final)*

**2. Lancer l'application avec Docker**
```bash
sudo docker compose up --build -d
```
Docker va maintenant construire l'image du backend et lancer les conteneurs du frontend et du backend.

---

## Étape 4 : Connexion

1.  Avec votre smartphone ou ordinateur, cherchez les réseaux Wi-Fi.
2.  Connectez-vous au réseau **Piratebox-reborn** avec le mot de passe `partagezmoi`.
3.  Ouvrez un navigateur web et allez à l'adresse :
    **http://192.168.4.1:8080**

Vous devriez voir l'interface de Piratebox-reborn et être capable de partager des fichiers !
