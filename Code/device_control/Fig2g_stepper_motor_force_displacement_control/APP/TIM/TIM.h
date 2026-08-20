#ifndef _TIM_H
#define _TIM_H
#include "stm32f10x.h"
#include "UsartAdcDma.h"
/****** 相关参数定义与声明 ******/
#define TicPeriod	100												// 计时周期 单位：ms

extern int HallValueDifference[NumOfSeg][NumOfSMA];
extern u16 HallValue_now[NumOfSeg][NumOfSMA];
extern u16 HallValue_past[NumOfSeg][NumOfSMA];

/********* 相关函数声明 *********/
void TIM_init(void);
void DifferenceDataPretreat(void);
#endif
