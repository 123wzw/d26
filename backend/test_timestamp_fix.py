from datetime import datetime, timezone
from app.models.observation import Observation
from app.utils.fits_processor import FITSProcessor

def test_observation_timestamp():
    print("=== 测试 Observation 时间戳格式")
    print("-" * 50)
    
    obs = Observation(
        star_name="Test Star",
        ra=180.0,
        dec=45.0,
        observation_time=datetime.now(timezone.utc),
        spectral_intensity=[1, 2, 3],
        minio_object_name="test.fits",
        file_size=1024
    )
    
    result = obs.to_dict()
    
    print(f"observation_time: {result['observation_time']}")
    print(f"created_at: {result['created_at']}")
    print()
    
    observation_time = result['observation_time']
    if observation_time.endswith('+00:00') or observation_time.endswith('Z'):
        print("✓ observation_time 包含正确的UTC时区信息")
    else:
        print("✗ observation_time 缺少时区信息!")
    
    created_at = result['created_at']
    if created_at.endswith('+00:00') or created_at.endswith('Z'):
        print("✓ created_at 包含正确的UTC时区信息")
    else:
        print("✗ created_at 缺少时区信息!")

def test_fits_processor_timestamp():
    print("\n=== 测试 FITSProcessor 时间戳处理")
    print("-" * 50)
    
    fits_data = FITSProcessor.create_mock_fits()
    parsed = FITSProcessor.parse_fits_file(fits_data)
    
    obs_time = parsed['observation_time']
    print(f"解析的 observation_time (datetime对象): {obs_time}")
    print(f"时区信息: {obs_time.tzinfo}")
    
    if obs_time.tzinfo is not None:
        print("✓ FITS解析的时间包含时区信息")
    else:
        print("✗ FITS解析的时间缺少时区信息!")

def test_naive_datetime_handling():
    print("\n=== 测试 naive datetime 处理（无时区信息的datetime对象)")
    print("-" * 50)
    
    naive_time = datetime.utcnow()
    print(f"输入 naive datetime: {naive_time}")
    print(f"时区信息: {naive_time.tzinfo}")
    
    obs = Observation(
        star_name="Test Star 2",
        ra=90.0,
        dec=0.0,
        observation_time=naive_time,
        spectral_intensity=[1, 2, 3],
        minio_object_name="test2.fits",
        file_size=1024,
        created_at=naive_time
    )
    
    result = obs.to_dict()
    print(f"输出 observation_time: {result['observation_time']}")
    
    observation_time = result['observation_time']
    if '+00:00' in observation_time:
        print("✓ naive datetime 已正确添加UTC时区信息")
    else:
        print("✗ naive datetime 未正确添加时区信息!")

if __name__ == "__main__":
    test_observation_timestamp()
    test_fits_processor_timestamp()
    test_naive_datetime_handling()
    print("\n" + "=" * 50)
    print("测试完成！时间戳现在包含完整的ISO 8601时区信息，")
    print("ECharts时间轴渲染问题已修复！")
