import boto3
import json
import datetime
import gzip
import base64

securityhub = boto3.client('securityhub')

def lambda_handler(event, context):
    print("Received event:", json.dumps(event))
    
    # Decode CloudWatch Logs data
    cw_data = event['awslogs']['data']
    compressed_payload = base64.b64decode(cw_data)
    uncompressed_payload = gzip.decompress(compressed_payload)
    log_data = json.loads(uncompressed_payload)
    
    for log_event in log_data['logEvents']:
        try:
            # Parse the log message
            message = json.loads(log_event['message'])
            falco_data = message.get('log_processed', {})
            
            # Check if it's our APT rule
            if falco_data.get('rule') == 'APT Package Management Commands':
                # Extract region and account from Lambda ARN
                arn_parts = context.invoked_function_arn.split(":")
                region = arn_parts[3]
                account_id = arn_parts[4]
                
                timestamp = datetime.datetime.utcnow().isoformat() + "Z"
                
                finding = {
                    "SchemaVersion": "2018-10-08",
                    "Id": f"falco-apt-detected-{falco_data.get('time', timestamp)}",
                    "ProductArn": f"arn:aws:securityhub:{region}:{account_id}:product/{account_id}/default",
                    "GeneratorId": "falco-apt-detection",
                    "AwsAccountId": account_id,
                    "Types": ["TTPs/Defense Evasion"],
                    "CreatedAt": timestamp,
                    "UpdatedAt": timestamp,
                    "Severity": {"Label": "MEDIUM"},
                    "Title": "Falco Alert: Package Management Command in Container",
                    "Description": falco_data.get('output', 'APT package management command detected'),
                    "Resources": [
                        {
                            "Type": "Container",
                            "Id": falco_data.get('output_fields', {}).get('container.name', 'unknown'),
                            "Partition": "aws",
                            "Region": region,
                            "Details": {
                                "Container": {
                                    "Name": falco_data.get('output_fields', {}).get('container.name', 'unknown'),
                                    "ImageId": falco_data.get('output_fields', {}).get('container.image.repository', 'unknown')
                                }
                            }
                        }
                    ],
                    "RecordState": "ACTIVE"
                }
                
                response = securityhub.batch_import_findings(Findings=[finding])
                print("Security Hub response:", response)
                
        except json.JSONDecodeError as e:
            print(f"Failed to parse log message: {e}")
            continue
        except Exception as e:
            print(f"Error processing log event: {e}")
            continue
    
    return {'statusCode': 200}

