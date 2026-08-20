#ifndef _TLC1543_H
#define _TLC1543_H
#include "stm32F10x.h"
#include "delay.h"

/*
STM32F10X<=>TLC1543

PB6=>CS
PB5=>EOC
PB0=>IOCLK
PB2=>DOUT
PB1=>ADDR
*/

//TLC1543	引脚定义PB
#define IOCLK GPIO_Pin_0
#define ADDR  GPIO_Pin_1
#define DOUT  GPIO_Pin_7
#define EOC   GPIO_Pin_5
#define CS    GPIO_Pin_6

// 采样数据的基本参数
#define NUMOFSMA 			4
#define NUMOFSEG 			6
#define GROUPOFSENSOR 		4

#if (NUMOFSEG == 1)
	#define SCANCHANNAL		3
#else	
	#define SCANCHANNAL 	4 //(NUMOFSEG/2)*3
#endif

#if (NUMOFSEG > 1) && (GROUPOFSENSOR != 1)
	#define CTRLCHANNAL 	6
#else
	#if (NUMOFSEG > 1) && (GROUPOFSENSOR == 1)
		#define CTRLCHANNAL 	2
	#else
		#define CTRLCHANNAL 	1
	#endif
#endif

#if (GROUPOFSENSOR == 1)
	#define SERIALSENSOR	1
#else
	#define SERIALSENSOR	4
#endif

#define FACTOR 				10
#define PI 					3.14159

// 采样数据存储数组声明
extern u16 P[6];
extern u16 POSInitVolt[GROUPOFSENSOR*NUMOFSEG][GROUPOFSENSOR];
extern float POSInit[GROUPOFSENSOR*NUMOFSEG][GROUPOFSENSOR];
extern u16 ADCdata[GROUPOFSENSOR*NUMOFSEG][GROUPOFSENSOR];
extern float POSMeasure[GROUPOFSENSOR*NUMOFSEG][GROUPOFSENSOR];
extern float stress[GROUPOFSENSOR*NUMOFSEG];
extern float DPM[GROUPOFSENSOR*NUMOFSEG][GROUPOFSENSOR];



// ****** 插值点数据变量
#define LEN 37
extern float interpDatax[LEN];
extern float interpDatay[LEN];

void TLC1543_GPIOInit(void);
//void SENSORCTRL_GPIOInit(void);
u16 TLC1543_sampleData(u8 Channel);
float pwlineInterp(float xa[], float ya[], int length, float data, int flag);
void DataGet(void);
void PositionInit(void);
void DATAProcessing_AVG(void);

#endif
