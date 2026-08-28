
#ifndef __SENSOR_H
#define __SENSOR_H

#include  "Sensor.h"
#include  "stdio.h"
#include  "usart.h"
#include  "string.h"
#include   "spi.h"
#include  <math.h>

//力传感器数据滤波
#define FILTER_ALPHA     0.1f    // 低通滤波系数 (0.1-0.3)
#define WINDOW_SIZE      3       // 移动平均窗口大小
#define FORCE_THRESHOLD  50.0f   // 力突变阈值(单位0.1N)

void ForceFilter_Init(void);
float Smooth_Force_Filter(float raw_force);

//模拟力生成器
float Simulate_Force(void);
void mode_selection(uint16_t mode);

//超调与稳定时间检测
void OSC_Print_Result(void);
void OSC_Update(float current_target_speed);
void OSC_Init(void);

//传感器采集函数
#define DLY_TIM_Handle           (&htim7)   //从这里选us延时的定时器
#define FIN_PCL_NORMAL_HEAD_LEN   5         //功能码 + 地址 + 数据长度
#define TARGET_FORCE    		  3.0       //目标抓握z轴合力（0-255），单位1N
#define MAX_FORCE    			      80        //最大抓握z轴合力（0-255），单位0.1N
#define FORCE_SCALE               0.1f      //力传感器单位转牛顿

#define DRAG_STEADY_TIME          50        // 稳态持续x*10ms=0.5秒
#define FORCE_VARIANCE_THRES      3.0f      // 力变化阈值(单位0.1N)
#define SPEED_STEADY_THRES        25.0f     // 稳态速度阈值(RPM)
extern float f_buff[1024];
extern uint16_t m;

/* 带通滤波器参数 */
#define FS 100.0f          // 采样频率 (Hz) - 10ms中断对应100Hz
#define LOW_CUTOFF 10.0f   // 低频截止频率 (Hz)
#define HIGH_CUTOFF 40.0f  // 高频截止频率 (Hz)
float Bandpass_Process(float input);
void BandpassFilter_Init(void);

uint8_t crc8_cal(const uint8_t *puchMsg, uint32_t usDataLen);
uint8_t *module_ex_read(uint8_t func_code, uint16_t addr, uint16_t len);
void sensor_calibration(void);
void module_ex_test(void);
void delay_us(uint16_t nus);
void delay_ms(uint16_t nms);
 float *get_force(uint8_t num);
void all_get_force_z(void);
float *get_force5(void);
float *get_force4(void);
float *get_force3(void);
float *get_force2(void);
float *get_force1(void);
uint8_t *module_ex_read_5(uint8_t func_code, uint16_t addr, uint16_t len,uint8_t num);

void read_force(void);
void force_read_init(void);



 uint8_t *module_ex_read_4(uint8_t func_code, uint16_t addr, uint16_t len,uint8_t num);
  float *get_force_3(uint8_t num);
#endif
