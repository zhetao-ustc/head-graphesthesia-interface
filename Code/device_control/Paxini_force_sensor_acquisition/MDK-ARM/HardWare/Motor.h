#ifndef __MOTOR_H
#define __MOTOR_H

#include "main.h"
#include "tim.h"
#include "adc.h"
#include "usart.h"
#include "Sensor.h"

#define Motor_Num 4//定义电机个数为4个，1&2：MCP内收外展；3：PIP伸直；4：总弯曲
#define Hall_Num 4//定义关节霍尔个数为4个，1：MCP内收外展；2；MCP屈伸；3：PIP屈伸；4：DIP屈伸
#define Max_Angle 75*359.2
//*电机结构体*
typedef struct _Motor_Struct
{
	float TargetSpeed;//目标转速,单位为RPM，范围是120(20%)~690(100%)
	float CurrentSpeed;//实际转速,单位为RPM，范围是120(20%)~690(100%)
	float TargetAngle;//目标电机轴角度,单位为 °
	float CurrentAngle;//实际电机轴角度,单位为 °
	float TargetPosition;//目标关节位置,用HALL_AD值一一对应，单位为“1”
	float CurrentPosition;//实际关节位置,用HALL_AD值一一对应，单位为“1”
	uint8_t IOFlag;	
	float force;
	float target_force;
	float Turns;//转过的圈数
}Motor_Struct;
//*PID计算结构体*
typedef struct _PID_Increment_Struct
{
	float Kp,Ki,Kd;//三个PID参数
	float Error_Last1;//上次误差
	float Error_Last2;//上上次误差
	float Out_Last;//上次输出
}PID_Increment_Struct;




#define MASS        0.04f    // 虚拟质量(kg)
#define DAMPING     1.5f   // 阻尼系数(N·s/m)   理想阻尼比ζ=1时，B = 2*sqrt(M*K)
#define STIFFNESS   200.0f  // 刚度系数(N/m)   

#define DT          0.01f   // 10ms时间间隔(s)
/* 单位转换常数 */
#define RPM_TO_DEG_S 6.0f    // RPM转度/秒 (1 RPM = 6 deg/s)
#define FORCE_SCALE  0.1f    // 力传感器单位转牛顿
/* 机械参数 */
#define MOTOR_CIRCLE    70.0f     // 电机转动圈数
#define FINGER_ANGLE    90.0f     // 对应手指弯曲角度
#define GEAR_RATIO      (MOTOR_CIRCLE*359.2f/FINGER_ANGLE) // 280:1传动比
#define FINGER_RADIUS   0.1f      // 手指转动半径(m)
#define FULL_CIRCLE     359.2f    // 完整圆周角度

//拖动检测模块





extern Motor_Struct motor[Motor_Num];
extern PID_Increment_Struct PID_Speed[Motor_Num];
extern PID_Increment_Struct PID_Angle[Motor_Num];
extern PID_Increment_Struct PID_Position[Motor_Num];
extern uint16_t ADC_HallValue[Hall_Num];
extern float TargetPosition[Hall_Num];


void Motor_Init(void);//初始化
void HAL_TIM_PeriodElapsedCallback(TIM_HandleTypeDef *htim);//10ms中断执行
float PID_Increment(PID_Increment_Struct *PID, float Current, float Target);//增量式PID计算公式
void Set_Motor(uint8_t i, int16_t set_speed, uint8_t flag);//电机执行
float Get_Speed(uint8_t i);//各电机出轴当前转速获取
float Get_Angle(uint8_t i);//各电机出轴当前转过的角度获取
int16_t Cal_Angle_1(uint16_t AD1 , uint16_t AD2);//电机1：根据PIP角度AD值计算对应的电机圈数
int16_t Cal_Angle_2(uint16_t AD1 , uint16_t AD2);//电机2：根据PIP角度AD值计算对应的电机圈数
int16_t Cal_Angle_3(uint16_t AD);//电机3：根据PIP角度AD值计算对应的电机圈数
void Admittance_Update(void);
void Enable_Drag_Lock(uint8_t enable);
#endif
