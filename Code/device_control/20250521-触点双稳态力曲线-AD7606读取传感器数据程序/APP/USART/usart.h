#ifndef __usart_H
#define __usart_H
#include "stm32f10x.h"

//接收中断接收多字节数据
extern vu8 usart_datareceive[10];
extern vu8 interupt_flag;
extern vu8 data_flag;

void usart232_init(void);
void Send32bitData(u32 data);				
void Send16bitData(u16 data);
void Norule_Send16bitData(u16 data);
void SFarmOneSegDataSend(u16 data1, u16 data2, u16 data3);
//******************************/
//数据发送协议：
//连续发送两个 0xff 为数据帧开始
//******************************/

#endif
