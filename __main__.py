import os
import logging

from aiogram.client.default import DefaultBotProperties
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import FSInputFile
from aiogram.enums import ParseMode
from config import TOKEN

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Инициализация бота и диспетчера
bot = Bot(token=TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()


# Функция генерации конфигурации (из предыдущего примера)
def generate_config(region_num: str, object_num: str) -> str:
    hostname = f"{region_num}T{object_num}-MES2408"
    location = f"{region_num}T{object_num}"
    ip_address = f"10.{region_num}.{object_num}.114"
    gateway = f"10.{region_num}.{object_num}.113"

    config_template = f"""hostname "{hostname}"
system location "{location}"  
!
line console
  exec-timeout 120
!
line ssh
  exec-timeout 120
!
logging-server facility local0 severity emergencies ipv4 10.79.0.20 port 5045
logging-server facility local0 severity emergencies ipv4 10.79.0.50 port 5045
logging-server facility local0 severity alerts ipv4 10.79.0.20 port 5045
logging-server facility local0 severity alerts ipv4 10.79.0.50 port 5045
logging-server facility local0 severity critical ipv4 10.79.0.20 port 5045
logging-server facility local0 severity critical ipv4 10.79.0.50 port 5045
logging-server facility local0 severity errors ipv4 10.79.0.20 port 5045
logging-server facility local0 severity errors ipv4 10.79.0.50 port 5045
logging-server facility local0 severity warnings ipv4 10.79.0.20 port 5045
logging-server facility local0 severity warnings ipv4 10.79.0.50 port 5045
logging buffered 200
logging hostname-format ip
!
no spanning-tree
!
vlan 2,5,66
  vlan active
!            
version all
!
clock time source ntp
clock utc-offset +03:00  
!        
snmp-server enable traps snmp authentication  
snmp user fcisnmp
snmp community index 1 name encrypted idNC7rmd5fU= security fcisnmp
snmp group rocommunity user fcisnmp security-model v2c
snmp access rocommunity v2c read iso write iso notify iso
snmp view iso 1 included
snmp targetaddr 1 param 1 10.0.9.60
snmp targetaddr ADDR param TRAPS 10.0.9.60 taglist TAG
snmp targetparams TRAPS user fcisnmp security-model v2c message-processing v2c
snmp notify fcisnmp tag TAG type Trap
!
sntp
  set sntp client enabled
  set sntp client time-zone +03:00
  set sntp unicast-server ipv4 10.0.222.178 
  set sntp unicast-server ipv4 10.0.222.179 priority 2 
  set sntp unicast-server ipv4 10.0.222.180 priority 3 
!    
vlan 2 
  name "-=Archive=-"
! 
vlan 5 
  name "-=Management=-"
!
interface vlan 1
  no ip address
  shutdown
! 
interface vlan 5
  description "-=Management=-"
  ip address {ip_address} 255.255.255.248
! 
interface vlan 66
  shutdown
! 
interface gigabitethernet 0/1
  description "APKSH"
  switchport general allowed vlan add 2,5
  switchport port-security enable
  switchport port-security mac-limit 3
  switchport port-security violation discard-shutdown
  switchport port-security mode secure-permanent    
! 
interface gigabitethernet 0/2
  description "LAN"
  switchport mode access
  switchport port-security enable
  switchport port-security mac-limit 1
  switchport port-security violation discard-shutdown
  switchport port-security mode secure-permanent    
! 
interface gigabitethernet 0/3
  description "LAN"
  switchport mode access
  switchport port-security enable
  switchport port-security mac-limit 1
  switchport port-security violation discard-shutdown
  switchport port-security mode secure-permanent    
! 
interface gigabitethernet 0/4
  description "LAN"
  switchport mode access
  switchport port-security enable
  switchport port-security mac-limit 1
  switchport port-security violation discard-shutdown
  switchport port-security mode secure-permanent    
! 
interface gigabitethernet 0/5
  description "LAN"
  switchport mode access
  switchport port-security enable
  switchport port-security mac-limit 1
  switchport port-security violation discard-shutdown
  switchport port-security mode secure-permanent    
! 
interface gigabitethernet 0/6
  description "LAN"
  switchport mode access
  switchport port-security enable
  switchport port-security mac-limit 1
  switchport port-security violation discard-shutdown
  switchport port-security mode secure-permanent    
! 
interface gigabitethernet 0/7
  description "LAN"
  switchport mode access
  switchport port-security enable
  switchport port-security mac-limit 1
  switchport port-security violation discard-shutdown
  switchport port-security mode secure-permanent    
! 
interface gigabitethernet 0/8
  description "Archive"
  switchport mode access
  switchport access vlan 2
  switchport port-security enable
  switchport port-security mac-limit 1
  switchport port-security violation discard-shutdown
  switchport port-security mode secure-permanent    
! 
interface gigabitethernet 0/9
  description "EMPTY"
  switchport mode access
  switchport access vlan 66
  switchport port-security enable
  switchport port-security mac-limit 1
  switchport port-security violation discard-shutdown
  switchport port-security mode secure-permanent    
  shutdown
! 
interface gigabitethernet 0/10
  description "EMPTY"
  switchport mode access
  switchport access vlan 66
  switchport port-security enable
  switchport port-security mac-limit 1
  switchport port-security violation discard-shutdown
  switchport port-security mode secure-permanent    
  shutdown
! 
snmp-server enable traps cpu rate-limit 1
snmp-server enable traps cpu rate-limit 2
snmp-server enable traps cpu rate-limit 3
snmp-server enable traps cpu rate-limit 4
snmp-server enable traps cpu rate-limit 5
snmp-server enable traps cpu rate-limit 6
snmp-server enable traps cpu rate-limit 7
snmp-server enable traps cpu rate-limit 8
!
no ip routing
ip route 0.0.0.0  0.0.0.0 {gateway}
!
authorized-manager ip-source 10.0.9.40 255.255.255.248
authorized-manager ip-source 10.0.9.60
authorized-manager ip-source 10.{region_num}.0.60
!
set ip http disable
no feature telnet
!  
end"""
    return config_template


# Обработчик команды /start
@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    await message.answer(
        "🔧 <b>Генератор конфигураций MES2408 для КСА ТИК</b>\n\n"
        "Введи номер региона и номер КСА через пробел, например:\n"
        "<code>99 011</code>"
    )


# Обработчик текстовых сообщений
@dp.message(F.text)
async def handle_text(message: types.Message):
    try:
        text = message.text.strip()
        parts = text.split()

        if len(parts) != 2:
            await message.answer(
                "❌ Пожалуйста, введи два числа через пробел:\n<code>номер_региона номер_объекта</code>")
            return

        region_num, object_num = parts

        if not region_num.isdigit() or not object_num.isdigit():
            await message.answer("❌ Номера региона и объекта должны быть числами!")
            return

        # Генерируем конфигурацию
        config = generate_config(region_num, object_num)
        filename = f"MES2408C_{region_num}T{object_num}.cfg"

        # Сохраняем во временный файл
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(config)

        # Отправляем файл пользователю
        document = FSInputFile(filename, filename=filename)
        await message.answer_document(
            document=document,
            caption=f"✅ Конфигурация для {region_num}T{object_num}"
        )

        # Удаляем временный файл
        os.remove(filename)

    except Exception as e:
        logger.error(f"Ошибка: {e}")
        await message.answer("⚠️ Произошла ошибка при генерации конфигурации")


# Запуск бота
async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    import asyncio

    asyncio.run(main())