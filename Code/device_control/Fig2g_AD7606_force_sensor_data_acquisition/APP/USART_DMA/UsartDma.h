#ifndef _UsartDma_H
#define _UsartDma_H
#include "stm32f10x.h"
#include "TLC1543.h"
#include "math.h"
#include "PIDab.h"
#include "stdio.h"
#include <string.h>
#include <stdarg.h>

// 串口数据接收数组声明
extern u8 UsartData[119];
extern u8 mode;
extern float SDPM[GROUPOFSENSOR*NUMOFSEG][NUMOFSMA];
//int fputc(int ch, FILE *f);

/****** 相关函数声明 ******/
void Usart_Dma_Init(void);
void Norule_Send16bitData(u16 data);
void ReceiveDATAProcessing(void);
void USART_OUT(USART_TypeDef* USARTx, uint8_t *Data,...);


#endif
