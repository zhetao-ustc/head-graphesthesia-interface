#ifndef _UsartAdcDma_H
#define _UsartAdcDma_H
#include "stm32f10x.h"

//****** 相关参数定义与声明 ******//
#define NumOfSeg 6												// 关节数量
#define NumOfSensor 9											// 单节传感器数量

extern u8 UsartData[2+1+4*2+1];					// 数据帧 = [head1, head2, mode, datap_H, datap_L, ..., datas_H, datas_L, ..., datanum](2+1+2*NumOfSeg*NumOfSMA+2*NumOfSeg*NumOfSMA+1)
extern signed short Received_data[1+4];		// 串口处理后的数据顺序:模式+位置+速度
extern u16 AdcData[NumOfSeg*3][NumOfSMA];
extern u16 AdcDataSum[NumOfSeg*3][NumOfSMA];
extern u16 filter_queue[NumOfSeg][NumOfSMA][N];

//********* 相关函数声明 *********//
void Usart_Dma_init(void);										// 初始化串口1以及与之对应的DMA通道
void ADC_DMA_init(void);										// 初始化ADC1以及与之对应的DMA通道
void UsartDataProcess(void);									// 对DMA接收的串口数据按照一定顺序进行转化，从u8转到u16
void Usart_Send16bitData(u16 data);								// 使用串口发送u16数据
void AdcDataPreprocess(void);									// 对ADC采集的数据进行预处理，输入数据处理队列，在主函数循环前进行
void AdcDataProcess(void);										// 均值限幅滤波

#endif
