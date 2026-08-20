#ifndef _PID_H
#define _PID_H
#include "stm32f10x.h"
#include "UsartAdcDma.h"
#include "PCA9685.h"
#include "I2Csml.h"
#include "math.h"

//****** 定义结构体数据类型 ******//
typedef struct 
	{
		int HallValueActual;
		int HallValueActual_last;
		int HallValueSet;
		float Integral;
		float Differential;
		float Err0;
		float Err1;
		float Err2;
		float Kp;
		float Ki;
		float Kd;
		int PIDp_output;		
	}PID_P_struct;
	
typedef struct 
	{
		int speedactual;
		int speed_set;
		float Integral;
		float Differential;
		float Err0;
		float Err1;
		float Err2;
		float Kp;
		float Ki;
		float Kd;
		int PIDs_output;
	}PID_S_struct;

//****** 定义关节数量，每根SMA独立PID控制 ******//	
extern PID_P_struct PIDp[NumOfSeg][3];
extern PID_S_struct PIDs[NumOfSeg][3];

//****** 相关函数声明 ******//	
void PID_PositionInit( float kp_p, float ki_p, float kd_p);
void PID_SpeedInit(float kp_s, float ki_s, float kd_s);	
void PID_RefreshData(void);
void PIDControl(int position_field);

#endif
