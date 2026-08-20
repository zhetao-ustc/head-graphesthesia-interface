#ifndef __LED_H
#define __LED_H
#include "stm32f10x.h"

void LED_Init(void);
static void TIMx_Mode_Config(void);
static void TIMx_GPIO_Config(void); 
void TIMx_PWM_Init(void);
void NVIC_Configuration(void);
#endif
