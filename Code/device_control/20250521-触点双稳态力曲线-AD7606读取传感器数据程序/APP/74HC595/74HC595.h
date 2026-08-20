#ifndef _74HC595_H
#define _74HC595_H
#include "stm32f10x.h"
#include "delay.h"

#define SCLR GPIO_Pin_0		// PF0 => SCLR
#define SCK  GPIO_Pin_1		// PF1 => SCK
#define RCK  GPIO_Pin_2		// PF2 => RCK
#define OE   GPIO_Pin_3		// PF3 => OE
#define SI   GPIO_Pin_4		// PF4 => SI

void GPIO74HC595_init(void);
void SendData74HC595(u8 data);

#endif
