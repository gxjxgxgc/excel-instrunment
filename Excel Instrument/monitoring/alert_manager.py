import time
import smtplib
from email.mime.text import MIMEText
from datetime import datetime, timedelta
from prometheus_client import Gauge
from config import Config

ALERT_LAST_SENT = {}

class AlertManager:
    def __init__(self):
        self.alert_rules = [
            {
                'name': 'high_error_rate',
                'threshold': 10,
                'window_minutes': 5,
                'message': '错误率过高！'
            },
            {
                'name': 'slow_response',
                'threshold': 30,
                'window_minutes': 5,
                'message': '响应时间过长！'
            }
        ]
    
    def check_alert_cooldown(self, alert_name, cooldown_minutes=10):
        if alert_name in ALERT_LAST_SENT:
            elapsed = datetime.utcnow() - ALERT_LAST_SENT[alert_name]
            if elapsed < timedelta(minutes=cooldown_minutes):
                return False
        return True
    
    def send_email_alert(self, subject, body, to_email):
        try:
            msg = MIMEText(body)
            msg['Subject'] = f'[Alert] {subject}'
            msg['From'] = Config.EMAIL_FROM
            msg['To'] = to_email
            
            with smtplib.SMTP(Config.SMTP_HOST, Config.SMTP_PORT) as server:
                server.starttls()
                server.login(Config.SMTP_USER, Config.SMTP_PASSWORD)
                server.send_message(msg)
            
            return True
        except Exception as e:
            print(f'邮件发送失败: {e}')
            return False
    
    def send_webhook_alert(self, url, data):
        try:
            import requests
            requests.post(url, json=data, timeout=5)
            return True
        except Exception as e:
            print(f'Webhook发送失败: {e}')
            return False
    
    def evaluate_alerts(self):
        from monitoring.prometheus_metrics import ERROR_COUNT
        
        for rule in self.alert_rules:
            if not self.check_alert_cooldown(rule['name']):
                continue
            
            if rule['name'] == 'high_error_rate':
                if self._check_error_rate(rule['threshold'], rule['window_minutes']):
                    self._trigger_alert(rule)
            
            elif rule['name'] == 'slow_response':
                if self._check_response_time(rule['threshold'], rule['window_minutes']):
                    self._trigger_alert(rule)
    
    def _check_error_rate(self, threshold, window_minutes):
        return False
    
    def _check_response_time(self, threshold, window_minutes):
        return False
    
    def _trigger_alert(self, rule):
        ALERT_LAST_SENT[rule['name']] = datetime.utcnow()
        
        alert_data = {
            'alert_name': rule['name'],
            'message': rule['message'],
            'timestamp': datetime.utcnow().isoformat()
        }
        
        print(f'⚠️ 触发告警: {rule["name"]} - {rule["message"]}')
        
        if hasattr(Config, 'ALERT_EMAIL'):
            self.send_email_alert(
                subject=rule['name'],
                body=rule['message'],
                to_email=Config.ALERT_EMAIL
            )

alert_manager = AlertManager()
