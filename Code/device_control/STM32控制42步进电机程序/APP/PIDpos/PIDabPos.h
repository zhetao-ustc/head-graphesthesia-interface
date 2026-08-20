#ifndef _PIDabPos_H
#define _PIDabPos_H
#include "stm32f10x.h"
#include "stdio.h"
#include "UsartAdcDma.h"
#include "TIM.h"
#include "PCA9685.h"
//****** 定义结构体数据类型 ******//
typedef struct 
	{
		int HallValue_Actual;											// 霍尔值实际数值
		signed short HallValue_Set;										// 霍尔值设定数值
		float Integral;													// 偏差值的积分值
		float Err0;														// 本次偏差值
		float Err1;														// 上次偏差值
		float Kp;
		float Ki;
		float Kd;
		float ab_PIDp_output;											// 位置环输出（速度环输入）
	}ab_PID_P_struct;
	
extern ab_PID_P_struct PIDp[NumOfSeg][3];
	
//******** 相关函数声明 ********//
void ab_PID_init(void);
void ab_PID_realize(void);
#endif
