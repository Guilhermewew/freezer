import os
import time
import subprocess
import psutil
from plyer import notification

# --- CONFIGURAÇÕES ---
LIMITE_CPU = 90.0  # Porcentagem máxima recomendada de CPU
LIMITE_RAM = 92.0  # Porcentagem máxima recomendada de RAM
INTERVALO_CHECAGEM = 5  # Tempo em segundos entre as análises


def enviar_notificacao(titulo, mensagem):
    """Envia uma notificação nativa para o sistema operacional."""
    try:
        notification.notify(
            title=titulo,
            message=mensagem,
            app_name="Anti-Freeze System",
            timeout=5
        )
    except Exception as e:
        print(f"Erro ao enviar notificação: {e}")


def encerrar_processos_travados():
    """Identifica e finaliza processos que não estão respondendo (especialmente no Windows)."""
    if os.name == 'nt':  # Se for Windows
        try:
            # O comando taskkill filtra tarefas que estão travadas (status eq NOT RESPONDING)
            resultado = subprocess.run(
                'taskkill /F /FI "STATUS eq NOT RESPONDING"', 
                shell=True, 
                capture_output=True, 
                text=True
            )
            if "SUCESSO" in resultado.stdout or "SUCCESS" in resultado.stdout:
                enviar_notificacao(
                    "Processo Travado Eliminado", 
                    "Um programa que não estava respondendo foi fechado para evitar o congelamento."
                )
        except Exception as e:
            print(f"Erro ao executar taskkill: {e}")
    else:
        # Para sistemas baseados em Unix (Linux/macOS)
        for proc in psutil.process_iter(['pid', 'name', 'status']):
            try:
                if proc.info['status'] == psutil.STATUS_ZOMBIE:
                    proc.kill()
                    enviar_notificacao("Processo Zumbi Eliminado", f"O processo {proc.info['name']} foi encerrado.")
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass


def otimizar_memoria():
    """Tenta alertar e fechar processos extremamente pesados se o sistema estiver crítico."""
    # Lista dos maiores consumidores de RAM no momento
    processos = []
    for proc in psutil.process_iter(['pid', 'name', 'memory_percent']):
        try:
            processos.append(proc.info)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass
    
    # Ordena pelo maior uso de memória
    processos = sorted(processos, key=lambda x: x['memory_percent'], reverse=True)
    
    if processos:
        maior_consumidor = processos[0]
        # Alerta o usuário sobre quem está devorando a memória
        enviar_notificacao(
            "Alerta de Memória Crítica!",
            f"O processo '{maior_consumidor['name']}' está consumindo muita memória. Considere fechá-lo."
        )


def monitorar_sistema():
    """Função principal que roda em loop monitorando o hardware."""
    print("Anti-Freeze iniciado com sucesso. Monitorando o sistema...")
    enviar_notificacao("Anti-Freeze Ativo", "Seu notebook agora está protegido contra congelamentos.")
    
    while True:
        try:
            uso_cpu = psutil.cpu_percent(interval=1)
            uso_ram = psutil.virtual_memory().percent
            
            # 1. Verifica se há processos oficialmente travados (Not Responding)
            encerrar_processos_travados()
            
            # 2. Verifica se o hardware atingiu níveis críticos
            if uso_cpu > LIMITE_CPU or uso_ram > LIMITE_RAM:
                print(f"[ALERTA] CPU: {uso_cpu}% | RAM: {uso_ram}%")
                otimizar_memoria()
                
                # Se a situação estiver extremamente crítica (ex: acima de 96% de RAM),
                # você pode programar para fechar automaticamente abas pesadas do navegador, se desejar.
                
            time.sleep(INTERVALO_CHECAGEM)
            
        except KeyboardInterrupt:
            print("\nMonitoramento encerrado pelo usuário.")
            break
        except Exception as e:
            print(f"Ocorreu um erro no loop: {e}")
            time.sleep(5)


if __name__ == "__main__":
    monitorar_sistema()