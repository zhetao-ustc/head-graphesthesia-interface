#ifndef _PIDab_H
#define _PIDab_H
#include "stm32f10x.h"
#include "UsartDma.h"
#include "TLC1543.h"
#include "PCA9685.h"

//****** 定义结构体数据类型 ******//
typedef struct 
	{
		float HallValue_Actual;											// 霍尔值实际数值
		float deltaHallValue_Actual;
		float HallValue_Set;											// 霍尔值设定数值
		float deltaHallValue_Set;
		float Integral_P;												// 偏差值的积分值
		float Integral_S;
		float Differential_P;    							//偏差的微分值
		float Pid_output;
		float ErrP0;													// 本次偏差值
		float ErrS0;
		float ErrP1;													// 上次偏差值
		float ErrS1;
		float Kpp;
		float Kpi;
		float Kpd;
		float Kspp;
		float Kspi;
		float Kspd;	
		float Kssp;
		float Kssi;
		float Kssd;		
		int ab_PIDp_output;											// 位置环输出（速度环输入）
		int ab_PIDs_output;
		int time_flag;
		
		unsigned char dir_0 ;
		unsigned char flag_mode ;
		unsigned int wait_time ;
		
		float max_HallValue;   //max value
		float min_HallValue;   //min value

	}ab_PID_struct;

extern ab_PID_struct PID[2*NUMOFSEG][GROUPOFSENSOR];
extern u16 PWMRatio1,PWMRatio2;
extern u32 dt1,dt2;
//extern int time_flag;
//extern int Stop_Flag;
//extern int Fan ;
//******** 相关函数声明 ********//
void ab_PID_init(void);
void ab_PID_realize(void);
void realize_pid(void);
float pwm_lim(float output);
#endif
