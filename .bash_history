sudo systemctl start carpoolbot
sudo systemctl start carpoolbot     # Запустить бота
sudo systemctl is-enabled carpoolbot # Проверить автозапуск
sudo systemctl start carpoolbot 
sudo systemctl status carpoolbot 
sudo systemctl status carpoolbot
sudo systemctl stop carpoolbot
sudo systemctl status carpoolbot
sudo systemctl restart carpoolbot
sudo journalctl -u carpoolbot -f
sudo systemctl stop carpoolbot      # Остановить бота
sudo systemctl start carpoolbot
sudo systemctl restart carpoolbot
sudo journalctl -u carpoolbot -f
1400555
0 updates can be applied immediately.
73 additional security updates can be applied with ESM Infra.
Learn more about enabling ESM Infra service for Ubuntu 20.04 at
https://ubuntu.com/20-04
New release '22.04.5 LTS' available.
Run 'do-release-upgrade' to upgrade to it.
*** System restart required ***
Last login: Sat Dec 13 22:05:37 2025 from 109.198.224.150
root@1400555:~# sudo systemctl restart carpoolbot
root@1400555:~# sudo journalctl -u carpoolbot -f
-- Logs begin at Fri 2025-12-12 14:18:56 CET. --
Dec 14 16:51:06 1400555.vds.as210546.net carpoolbot[129584]: 2025-12-14 16:51:06,136 - aiogram.event - INFO - Update id=48036346 is handled. Duration 28 ms by bot id=8206789607
Dec 14 16:51:08 1400555.vds.as210546.net carpoolbot[129584]: 2025-12-14 16:51:08,089 - aiogram.event - INFO - Update id=48036347 is handled. Duration 65 ms by bot id=8206789607
Dec 14 16:51:09 1400555.vds.as210546.net carpoolbot[129584]: 2025-12-14 16:51:09,875 - aiogram.event - INFO - Update id=48036348 is handled. Duration 48 ms by bot id=8206789607
Dec 14 16:51:10 1400555.vds.as210546.net carpoolbot[129584]: 2025-12-14 16:51:10,854 - aiogram.event - INFO - Update id=48036349 is handled. Duration 135 ms by bot id=8206789607
Dec 14 16:51:11 1400555.vds.as210546.net carpoolbot[129584]: 2025-12-14 16:51:11,769 - handlers.booking - ERROR - Ошибка при бронировании: name 'is_user_globally_blocked' is not defined
Dec 14 16:51:11 1400555.vds.as210546.net carpoolbot[129584]: Traceback (most recent call last):
Dec 14 16:51:11 1400555.vds.as210546.net carpoolbot[129584]:   File "/root/handlers/booking.py", line 47, in handle_booking
Dec 14 16:51:11 1400555.vds.as210546.net carpoolbot[129584]:     if await is_user_globally_blocked(callback.from_user.id):
Dec 14 16:51:11 1400555.vds.as210546.net carpoolbot[129584]: NameError: name 'is_user_globally_blocked' is not defined
Dec 14 16:51:11 1400555.vds.as210546.net carpoolbot[129584]: 2025-12-14 16:51:11,905 - aiogram.event - INFO - Update id=48036350 is handled. Duration 137 ms by bot id=8206789607
0 updates can be applied immediately.
73 additional security updates can be applied with ESM Infra.
Learn more about enabling ESM Infra service for Ubuntu 20.04 at
https://ubuntu.com/20-04
New release '22.04.5 LTS' available.
Run 'do-release-upgrade' to upgrade to it.
*** System restart required ***
Last login: Sat Dec 13 22:05:37 2025 from 109.198.224.150
root@1400555:~# sudo systemctl restart carpoolbot
root@1400555:~# sudo journalctl -u carpoolbot -f
-- Logs begin at Fri 2025-12-12 14:18:56 CET. --
Dec 14 16:51:06 1400555.vds.as210546.net carpoolbot[129584]: 2025-12-14 16:51:06,136 - aiogram.event - INFO - Update id=48036346 is handled. Duration 28 ms by bot id=8206789607
Dec 14 16:51:08 1400555.vds.as210546.net carpoolbot[129584]: 2025-12-14 16:51:08,089 - aiogram.event - INFO - Update id=48036347 is handled. Duration 65 ms by bot id=8206789607
Dec 14 16:51:09 1400555.vds.as210546.net carpoolbot[129584]: 2025-12-14 16:51:09,875 - aiogram.event - INFO - Update id=48036348 is handled. Duration 48 ms by bot id=8206789607
Dec 14 16:51:10 1400555.vds.as210546.net carpoolbot[129584]: 2025-12-14 16:51:10,854 - aiogram.event - INFO - Update id=48036349 is handled. Duration 135 ms by bot id=8206789607
Dec 14 16:51:11 1400555.vds.as210546.net carpoolbot[129584]: 2025-12-14 16:51:11,769 - handlers.booking - ERROR - Ошибка при бронировании: name 'is_user_globally_blocked' is not defined
Dec 14 16:51:11 1400555.vds.as210546.net carpoolbot[129584]: Traceback (most recent call last):
Dec 14 16:51:11 1400555.vds.as210546.net carpoolbot[129584]:   File "/root/handlers/booking.py", line 47, in handle_booking
Dec 14 16:51:11 1400555.vds.as210546.net carpoolbot[129584]:     if await is_user_globally_blocked(callback.from_user.id):
Dec 14 16:51:11 1400555.vds.as210546.net carpoolbot[129584]: NameError: name 'is_user_globally_blocked' is not defined
Dec 14 16:51:11 1400555.vds.as210546.net carpoolbot[129584]: 2025-12-14 16:51:11,905 - aiogram.event - INFO - Update id=48036350 is handled. Duration 137 ms by bot id=8206789607
sudo systemctl stop carpoolbot
sudo systemctl restart carpoolbot
date
root@1400555:~# sudo systemctl restart carpoolbot
sudo systemctl restart carpoolbot
sudo systemctl stop carpoolbot 
sudo systemctl start carpoolbot
