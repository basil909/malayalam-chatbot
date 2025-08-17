#!/usr/bin/env python3
"""
Production monitoring script for VAKYAM AI
"""
import requests
import time
import logging
import json
import os
import psutil
from datetime import datetime
from pathlib import Path

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('monitor.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class VakyamMonitor:
    """Production monitoring for VAKYAM AI"""
    
    def __init__(self, base_url='http://localhost:3000'):
        self.base_url = base_url
        self.rasa_url = os.environ.get('RASA_API_URL', 'http://localhost:5005')
        self.alerts = []
        
    def check_health(self):
        """Check application health"""
        try:
            response = requests.get(f'{self.base_url}/health', timeout=10)
            if response.status_code == 200:
                data = response.json()
                logger.info(f"Health check passed: {data['status']}")
                return True, data
            else:
                logger.error(f"Health check failed: {response.status_code}")
                return False, {"error": f"HTTP {response.status_code}"}
        except Exception as e:
            logger.error(f"Health check error: {e}")
            return False, {"error": str(e)}
    
    def check_rasa_status(self):
        """Check Rasa server status"""
        try:
            response = requests.get(f'{self.rasa_url}/status', timeout=10)
            if response.status_code == 200:
                logger.info("Rasa server is healthy")
                return True, response.json()
            else:
                logger.error(f"Rasa server error: {response.status_code}")
                return False, {"error": f"HTTP {response.status_code}"}
        except Exception as e:
            logger.error(f"Rasa server error: {e}")
            return False, {"error": str(e)}
    
    def check_chat_functionality(self):
        """Test basic chat functionality"""
        try:
            test_message = "Hello, this is a test message"
            response = requests.post(
                f'{self.base_url}/send_message',
                json={'message': test_message},
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                if 'messages' in data and data['messages']:
                    logger.info("Chat functionality test passed")
                    return True, data
                else:
                    logger.error("Chat returned empty response")
                    return False, {"error": "Empty response"}
            else:
                logger.error(f"Chat test failed: {response.status_code}")
                return False, {"error": f"HTTP {response.status_code}"}
                
        except Exception as e:
            logger.error(f"Chat test error: {e}")
            return False, {"error": str(e)}
    
    def check_system_resources(self):
        """Check system resource usage"""
        try:
            # CPU usage
            cpu_percent = psutil.cpu_percent(interval=1)
            
            # Memory usage
            memory = psutil.virtual_memory()
            memory_percent = memory.percent
            
            # Disk usage
            disk = psutil.disk_usage('/')
            disk_percent = disk.percent
            
            # Load average (Unix only)
            try:
                load_avg = os.getloadavg()
            except (OSError, AttributeError):
                load_avg = [0, 0, 0]  # Windows doesn't have load average
            
            resources = {
                'cpu_percent': cpu_percent,
                'memory_percent': memory_percent,
                'disk_percent': disk_percent,
                'load_average': load_avg,
                'timestamp': datetime.now().isoformat()
            }
            
            # Check for resource alerts
            if cpu_percent > 80:
                self.alerts.append(f"High CPU usage: {cpu_percent}%")
            if memory_percent > 85:
                self.alerts.append(f"High memory usage: {memory_percent}%")
            if disk_percent > 90:
                self.alerts.append(f"High disk usage: {disk_percent}%")
            
            logger.info(f"System resources - CPU: {cpu_percent}%, Memory: {memory_percent}%, Disk: {disk_percent}%")
            return True, resources
            
        except Exception as e:
            logger.error(f"System resource check error: {e}")
            return False, {"error": str(e)}
    
    def check_log_files(self):
        """Check log files for errors"""
        try:
            log_files = ['app.log', 'monitor.log']
            error_count = 0
            
            for log_file in log_files:
                if Path(log_file).exists():
                    with open(log_file, 'r') as f:
                        # Read last 100 lines
                        lines = f.readlines()[-100:]
                        for line in lines:
                            if 'ERROR' in line.upper():
                                error_count += 1
            
            if error_count > 10:  # More than 10 errors in recent logs
                self.alerts.append(f"High error count in logs: {error_count}")
            
            logger.info(f"Log check completed - {error_count} recent errors found")
            return True, {"recent_errors": error_count}
            
        except Exception as e:
            logger.error(f"Log file check error: {e}")
            return False, {"error": str(e)}
    
    def check_cache_size(self):
        """Check cache directory size"""
        try:
            cache_dir = Path('.cache')
            if cache_dir.exists():
                total_size = sum(f.stat().st_size for f in cache_dir.rglob('*') if f.is_file())
                size_gb = total_size / (1024**3)
                
                if size_gb > 20:  # Alert if cache > 20GB
                    self.alerts.append(f"Large cache size: {size_gb:.2f}GB")
                
                logger.info(f"Cache size: {size_gb:.2f}GB")
                return True, {"cache_size_gb": size_gb}
            else:
                return True, {"cache_size_gb": 0}
                
        except Exception as e:
            logger.error(f"Cache size check error: {e}")
            return False, {"error": str(e)}
    
    def run_full_check(self):
        """Run all monitoring checks"""
        logger.info("Starting full system check...")
        
        results = {
            'timestamp': datetime.now().isoformat(),
            'checks': {},
            'alerts': []
        }
        
        # Run all checks
        checks = [
            ('health', self.check_health),
            ('rasa_status', self.check_rasa_status),
            ('chat_functionality', self.check_chat_functionality),
            ('system_resources', self.check_system_resources),
            ('log_files', self.check_log_files),
            ('cache_size', self.check_cache_size)
        ]
        
        for check_name, check_func in checks:
            try:
                success, data = check_func()
                results['checks'][check_name] = {
                    'success': success,
                    'data': data
                }
            except Exception as e:
                logger.error(f"Check {check_name} failed: {e}")
                results['checks'][check_name] = {
                    'success': False,
                    'data': {'error': str(e)}
                }
        
        # Add alerts
        results['alerts'] = self.alerts
        
        # Overall status
        all_critical_passed = all(
            results['checks'][check]['success'] 
            for check in ['health', 'rasa_status'] 
            if check in results['checks']
        )
        
        results['overall_status'] = 'healthy' if all_critical_passed else 'unhealthy'
        
        logger.info(f"Full check completed - Status: {results['overall_status']}")
        
        return results
    
    def save_results(self, results):
        """Save monitoring results to file"""
        try:
            # Create monitoring directory
            monitor_dir = Path('monitoring')
            monitor_dir.mkdir(exist_ok=True)
            
            # Save detailed results
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            results_file = monitor_dir / f'monitor_{timestamp}.json'
            
            with open(results_file, 'w') as f:
                json.dump(results, f, indent=2)
            
            # Save summary
            summary_file = monitor_dir / 'latest_summary.json'
            summary = {
                'timestamp': results['timestamp'],
                'overall_status': results['overall_status'],
                'alerts': results['alerts'],
                'critical_services': {
                    'flask': results['checks'].get('health', {}).get('success', False),
                    'rasa': results['checks'].get('rasa_status', {}).get('success', False),
                    'chat': results['checks'].get('chat_functionality', {}).get('success', False)
                }
            }
            
            with open(summary_file, 'w') as f:
                json.dump(summary, f, indent=2)
            
            logger.info(f"Results saved to {results_file}")
            
        except Exception as e:
            logger.error(f"Failed to save results: {e}")

def main():
    """Main monitoring function"""
    import argparse
    
    parser = argparse.ArgumentParser(description='VAKYAM AI Monitoring')
    parser.add_argument('--url', default='http://localhost:3000', 
                       help='Base URL of the application')
    parser.add_argument('--continuous', action='store_true',
                       help='Run continuous monitoring')
    parser.add_argument('--interval', type=int, default=300,
                       help='Monitoring interval in seconds (default: 300)')
    
    args = parser.parse_args()
    
    monitor = VakyamMonitor(args.url)
    
    if args.continuous:
        logger.info(f"Starting continuous monitoring (interval: {args.interval}s)")
        while True:
            try:
                results = monitor.run_full_check()
                monitor.save_results(results)
                
                # Print summary
                print(f"\n{'='*50}")
                print(f"Status: {results['overall_status'].upper()}")
                print(f"Time: {results['timestamp']}")
                if results['alerts']:
                    print(f"Alerts: {len(results['alerts'])}")
                    for alert in results['alerts']:
                        print(f"  - {alert}")
                print(f"{'='*50}\n")
                
                time.sleep(args.interval)
                
            except KeyboardInterrupt:
                logger.info("Monitoring stopped by user")
                break
            except Exception as e:
                logger.error(f"Monitoring error: {e}")
                time.sleep(60)  # Wait 1 minute before retrying
    else:
        # Single check
        results = monitor.run_full_check()
        monitor.save_results(results)
        
        # Print results
        print(json.dumps(results, indent=2))

if __name__ == '__main__':
    main()