@echo off
SET REGION=ap-south-1
SET BUCKET_NAME=drone-inspection-images-praveen-2024
SET STACK_NAME=drone-inspection-stack
SET PROJECT_ROOT=%~dp0

echo ========================================
echo  Drone Inspection - Deploy Script
echo  Region  : %REGION%
echo  Bucket  : %BUCKET_NAME%
echo  Stack   : %STACK_NAME%
echo ========================================

echo.
echo Deploying CloudFormation stack...
aws cloudformation deploy ^
  --template-file "%PROJECT_ROOT%infrastructure\cloudformation.yaml" ^
  --stack-name %STACK_NAME% ^
  --capabilities CAPABILITY_NAMED_IAM ^
  --parameter-overrides S3BucketName=%BUCKET_NAME% ^
  --region %REGION%

echo CloudFormation stack deployed!

echo.
echo Uploading Lambda functions...

cd "%PROJECT_ROOT%lambdas\create_inspection"
powershell Compress-Archive -Force -Path handler.py -DestinationPath "%TEMP%\create_inspection.zip"
aws lambda update-function-code --function-name drone-inspection-create-inspection --zip-file "fileb://%TEMP%\create_inspection.zip" --region %REGION%

cd "%PROJECT_ROOT%lambdas\list_inspections_by_warehouse"
powershell Compress-Archive -Force -Path handler.py -DestinationPath "%TEMP%\list_by_warehouse.zip"
aws lambda update-function-code --function-name drone-inspection-list-by-warehouse --zip-file "fileb://%TEMP%\list_by_warehouse.zip" --region %REGION%

cd "%PROJECT_ROOT%lambdas\list_inspections_by_drone"
powershell Compress-Archive -Force -Path handler.py -DestinationPath "%TEMP%\list_by_drone.zip"
aws lambda update-function-code --function-name drone-inspection-list-by-drone --zip-file "fileb://%TEMP%\list_by_drone.zip" --region %REGION%

cd "%PROJECT_ROOT%lambdas\generate_presigned_url"
powershell Compress-Archive -Force -Path handler.py -DestinationPath "%TEMP%\generate_presigned_url.zip"
aws lambda update-function-code --function-name drone-inspection-generate-presigned-url --zip-file "fileb://%TEMP%\generate_presigned_url.zip" --region %REGION%

cd "%PROJECT_ROOT%lambdas\list_images"
powershell Compress-Archive -Force -Path handler.py -DestinationPath "%TEMP%\list_images.zip"
aws lambda update-function-code --function-name drone-inspection-list-images --zip-file "fileb://%TEMP%\list_images.zip" --region %REGION%

echo.
echo ========================================
echo All Lambdas deployed successfully!
echo ========================================

echo.
echo Fetching API URL...
aws cloudformation describe-stacks --stack-name %STACK_NAME% --region %REGION% --query "Stacks[0].Outputs[?OutputKey=='ApiBaseUrl'].OutputValue" --output text

echo.
echo Done!
pause
```

---

## Your final folder structure should look like this:
```
drone-inspection/
├── deploy.bat                          ← NEW
├── README.md
├── infrastructure/
│   └── cloudformation.yaml            ← NEW
└── lambdas/
    ├── create_inspection/handler.py
    ├── list_inspections_by_warehouse/handler.py
    ├── list_inspections_by_drone/handler.py
    ├── generate_presigned_url/handler.py
    └── list_images/handler.py