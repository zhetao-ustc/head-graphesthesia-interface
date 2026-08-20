#ifndef _AdcDma_H
#define _AdcDma_H
#include "stm32f10x.h"

/****** 相关参数定义与声明 ******/
#define N 10
#define M 3												// 一节3个通道扫描采集

extern vu16 AD_Value[M];								
extern vu32 sum[M];
extern vu16 queue[M][N];

/****** 相关函数声明 ******/
void ADC_DMA_init(u8 num_channal);
void before_filter(void);
void Data_filter(void);

#endif
