#ifndef __TIMER_H
#define	__TIMER_H
#include "stm32f10x.h"
 
 
extern unsigned char Flag;
extern unsigned char TIM2_Pulse_TIM3_Counter_OK;
//void GPIO_Config(void);
void TIM2_Master__TIM3_Slave_Configuration(u32 PulseFrequency,u32 pulse);
void Frequence_Setting(u32 PulseFrequency);
void Output_Pulse(u16 Num);
void angle_set(u8 dir,u8 angle);
 
#endif /* __USART1_H */
