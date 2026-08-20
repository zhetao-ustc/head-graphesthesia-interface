#include "UsartDma.h"
#include <math.h>
#include "stm32f10x_it.h"
#include <string.h>
#include <stdio.h>
#include <stdarg.h>
u8 UsartData[119];
u8 mode;
float SDPM[GROUPOFSENSOR*NUMOFSEG][NUMOFSMA];
// 串口DMA初始化
//struct __FILE{ 
// int handle; 
//};
//   FILE __stdout;         
//   _sys_exit(int x){ 
//   x = x; 
//} 
////???fputc?? 
//int fputc(int ch, FILE *f){      
// while((USART1->SR&0X40)==0);
//    USART1->DR = (u8) ch;      
// return ch;
//}

//来自正点原子的单片机串口使用printf函数，没有上面两个重定向无效
struct __FILE{ 
 int handle; 
};

FILE __stdout;         
void _sys_exit(int x){ 
   x = x; 
} 
//重定向fputc
int fputc(int ch, FILE *f)
{
    while (!(USART1->SR & USART_SR_TXE)); 
    USART1->DR = (ch & 0xFF); 
    return ch;
}

void Usart_Dma_Init(void)
{
	GPIO_InitTypeDef GPIO_InitStruct;	
	USART_InitTypeDef USART_InitStruct;
	DMA_InitTypeDef DMA_InitStruct;
	
	RCC_APB2PeriphClockCmd(RCC_APB2Periph_USART1, ENABLE);
	RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOA, ENABLE);
	RCC_APB2PeriphClockCmd(RCC_APB2Periph_AFIO, ENABLE);
	RCC_AHBPeriphClockCmd(RCC_AHBPeriph_DMA1, ENABLE); 
	
	GPIO_InitStruct.GPIO_Speed = GPIO_Speed_50MHz;
	GPIO_InitStruct.GPIO_Pin = GPIO_Pin_9;
	GPIO_InitStruct.GPIO_Mode = GPIO_Mode_AF_PP;
	GPIO_Init(GPIOA, &GPIO_InitStruct);
	
	GPIO_InitStruct.GPIO_Speed = GPIO_Speed_50MHz;
	GPIO_InitStruct.GPIO_Pin = GPIO_Pin_10;
	GPIO_InitStruct.GPIO_Mode = GPIO_Mode_IN_FLOATING;
	GPIO_Init(GPIOA, &GPIO_InitStruct);	
	
	USART_InitStruct.USART_BaudRate = 115200;
	USART_InitStruct.USART_WordLength = USART_WordLength_8b;
	USART_InitStruct.USART_StopBits = USART_StopBits_1;
	USART_InitStruct.USART_Parity = USART_Parity_No;
	USART_InitStruct.USART_HardwareFlowControl = USART_HardwareFlowControl_None;
	USART_InitStruct.USART_Mode = USART_Mode_Tx | USART_Mode_Rx;
	USART_Init(USART1, &USART_InitStruct);
	
	DMA_DeInit(DMA1_Channel5);
	
	DMA_InitStruct.DMA_PeripheralBaseAddr = (u32)(&USART1->DR);
	DMA_InitStruct.DMA_MemoryBaseAddr = (u32)&UsartData;
	DMA_InitStruct.DMA_DIR = DMA_DIR_PeripheralSRC;
	DMA_InitStruct.DMA_BufferSize = 121;
	DMA_InitStruct.DMA_PeripheralInc = DMA_PeripheralInc_Disable;
	DMA_InitStruct.DMA_MemoryInc = DMA_MemoryInc_Enable;
	DMA_InitStruct.DMA_PeripheralDataSize = DMA_PeripheralDataSize_Byte;
	DMA_InitStruct.DMA_MemoryDataSize = DMA_MemoryDataSize_Byte;
	DMA_InitStruct.DMA_Mode = DMA_Mode_Circular;
	DMA_InitStruct.DMA_Priority = DMA_Priority_High;
	DMA_InitStruct.DMA_M2M = DMA_M2M_Disable;
	DMA_Init(DMA1_Channel5, &DMA_InitStruct);
	
	DMA_Cmd(DMA1_Channel5, ENABLE);

	USART_DMACmd(USART1, USART_DMAReq_Rx, ENABLE);
			
	USART_Cmd(USART1, ENABLE);
}
// 16位数据发送函数
void Norule_Send16bitData(u16 data)
{
	u8 data_seperated[] = {0, 0};
	u8 i = 0;
	
	data_seperated[0] = (data >> 8) & 0xff;
	data_seperated[1] = data & 0xff;
	
	for(i = 0;i < 2;i++)
	{
		USART_SendData(USART1,data_seperated[i]);  			
		while(USART_GetFlagStatus(USART1,USART_FLAG_TC)!=SET);
	}
}
// 串口接收数据转换（串口接收的角度为角度制，要转为弧度）

void USART_OUT(USART_TypeDef* USARTx, uint8_t *Data,...){ 

	while(*Data!=0){				                          //判断是否到达字符串结束符
            USART_SendData(USARTx,*Data);
						while(USART_GetFlagStatus(USARTx, USART_FLAG_TC)!=SET);
					 Data++;
		}
}

//void ReceiveDATAProcessing(void)
//{
//	u8 i;
//	u8 lenth_data = 0;
//	u8 x_sdpm,y_sdpm;
//  u8 flag_warning = 0; 
//		
//	int tmp_usart_data = 0; //数据包数字暂存值
//	if(UsartData[0] == 0xaa)
//	{
//		if(UsartData[1] == 0xaa)
//		{
//			if((UsartData[2] == 0xBB)&&(UsartData[3] == 0xBB))
//			{
////				mode = UsartData[4];//储存模式
//				
//				for(lenth_data = 0; (!((UsartData[lenth_data+4] == 0xaa)&&(UsartData[lenth_data+5] == 0xaa))&&lenth_data<115); lenth_data++);
//				
//				for(i=1;i<=lenth_data/3;i++)
//				{
//          tmp_usart_data = (UsartData[3*i+3]);  //数据格式转换
//					x_sdpm = UsartData[3*i+1]>> 4;
//					y_sdpm = UsartData[3*i+1] & 0X0F;
//					SDPM[x_sdpm][y_sdpm] = UsartData[3*i+2]*100 + (tmp_usart_data >> 4)*10 + (tmp_usart_data & 0X0F); //得到目标霍尔值
//					PID[x_sdpm][y_sdpm].flag_mode = 1;
//					
////					if((SDPM[x_sdpm][y_sdpm]>PID[x_sdpm][y_sdpm].max_HallValue)||(SDPM[x_sdpm][y_sdpm]<PID[x_sdpm][y_sdpm].min_HallValue))
////					{

////						USART_SendData(USART1, 0x0d);  		
////						while(USART_GetFlagStatus(USART1,USART_FLAG_TC)!=SET);
////						
////						flag_warning = 1;
////						USART_OUT(USART1,"The aim of position is out of range! ");

////						USART_SendData(USART1, 0x0d);  			
////						while(USART_GetFlagStatus(USART1,USART_FLAG_TC)!=SET);
////						
////						USART_OUT(USART1,"The wrong positon is X:");
////						USART_SendData(USART1, x_sdpm+0x30);  			
////						while(USART_GetFlagStatus(USART1,USART_FLAG_TC)!=SET);
////						USART_OUT(USART1," Y:");
////						USART_SendData(USART1, y_sdpm+0x30);  			
////						while(USART_GetFlagStatus(USART1,USART_FLAG_TC)!=SET);
////						
////						USART_SendData(USART1, 0x0d);  			
////						while(USART_GetFlagStatus(USART1,USART_FLAG_TC)!=SET);
////						
////						USART_OUT(USART1,"The range of its is:");
////						USART_SendData(USART1, (signed short)(PID[x_sdpm][y_sdpm].max_HallValue)/100+0x30);  			
////						while(USART_GetFlagStatus(USART1,USART_FLAG_TC)!=SET);
////						USART_SendData(USART1, (signed short)(PID[x_sdpm][y_sdpm].max_HallValue)%100/10+0x30);  			
////						while(USART_GetFlagStatus(USART1,USART_FLAG_TC)!=SET);
////						USART_SendData(USART1, (signed short)(PID[x_sdpm][y_sdpm].max_HallValue)%10+0x30);  			
////						while(USART_GetFlagStatus(USART1,USART_FLAG_TC)!=SET);
////						
////						USART_SendData(USART1, '~');  			
////						while(USART_GetFlagStatus(USART1,USART_FLAG_TC)!=SET);
////						
////						USART_SendData(USART1, (signed short)(PID[x_sdpm][y_sdpm].min_HallValue)/100+0x30);  			
////						while(USART_GetFlagStatus(USART1,USART_FLAG_TC)!=SET);
////						USART_SendData(USART1, (signed short)(PID[x_sdpm][y_sdpm].min_HallValue)%100/10+0x30);  			
////						while(USART_GetFlagStatus(USART1,USART_FLAG_TC)!=SET);
////						USART_SendData(USART1, (signed short)(PID[x_sdpm][y_sdpm].min_HallValue)%10+0x30);  			
////						while(USART_GetFlagStatus(USART1,USART_FLAG_TC)!=SET);
////						
////						USART_SendData(USART1, 0x0d);  		
////						while(USART_GetFlagStatus(USART1,USART_FLAG_TC)!=SET);
////					}
//				}

//			}
//			
//	}
//}
void ReceiveDATAProcessing(void)
{
//	u8 i,j;
//	u8 x_sdpm, y_sdpm, high8b, low8b;
//  u8 flag_warning = 0; 	
//	u16 high8 = 0, low8 = 0;
//	u16 temp_tar_hall[19] = {0};//数据包数字暂存值
//	u16 haller_8;

//	if(UsartData[38] == 13)
//	{
//		if(UsartData[39] == 10)
//		{
//			for(i=0;i<19;i++)
//			{
//				high8 = ((unsigned int)UsartData[2*i])<<8;  //获取高8数据
//				low8 = ((unsigned int)UsartData[2*i+1])&255;//获取低8位数据
//				temp_tar_hall[i] = (high8 | low8) - 32768;
//				if((i>=0)&&(i<3))
//				{
//					x_sdpm = 0;
//					y_sdpm = i+1;
//				}
//				else if((i>=3)&&(i<6))
//				{
//					x_sdpm = 1;
//					y_sdpm = (i-2);
//				}
//				else if((i>=6)&&(i<9))
//				{
//					x_sdpm = 2;
//					y_sdpm = (i-5);
//				}
//				else if((i>=9)&&(i<12))
//				{
//					x_sdpm = 3;
//					y_sdpm = (i-8);
//				}
//				else if((i>=12)&&(i<16))
//				{
//					x_sdpm = 4;
//					y_sdpm = (i-12);
//				}
//				else if((i>=16)&&(i<18))
//				{
//					x_sdpm = 5;
//					y_sdpm = (i-16);
//				}
//				else
//				{
//					x_sdpm = 5;
//					y_sdpm = 3;
//				}
//				SDPM[x_sdpm][y_sdpm] = temp_tar_hall[i]; //得到目标霍尔值
//				if(temp_tar_hall[i] >= 100)//判断输入目标霍尔值是否为有效值
//				{
//					PID[x_sdpm][y_sdpm].flag_mode = 1;//为有效值，开启相应的pid运算
//				}
//				else
//				{
//					PID[x_sdpm][y_sdpm].flag_mode = 0;
//					PID[x_sdpm+6][y_sdpm].flag_mode = 0;
//					PID[x_sdpm][y_sdpm].ab_PIDp_output = 0;
//					PID[x_sdpm+6][y_sdpm].ab_PIDp_output = 0;
//				}
//			 }
//			if (UsartData[40] == 1){
//				for(i=0;i<6;i++){
//					for(j=0;j<4;j++)
//					{
//						PID[i][j].time_flag = 2;//将pid运算flag置零
//					}
//				}
//				UsartData[40] = 0;
//			}
//			 for(i=0;i<19;i++)
//			 {
//				  haller_8 = temp_tar_hall[i]+32768;
//					high8b = haller_8 >> 8 ;
//					low8b = haller_8 & 255;
//					USART_SendData(USART1, high8b);  			
//					while(USART_GetFlagStatus(USART1,USART_FLAG_TXE)==Bit_RESET);
//					USART_SendData(USART1, low8b);  			
//					while(USART_GetFlagStatus(USART1,USART_FLAG_TXE)==Bit_RESET); 
//			 }
//			 //发送换行符
//				USART_SendData(USART1, 0x0D);  			
//				while(USART_GetFlagStatus(USART1,USART_FLAG_TXE)==Bit_RESET);
//				USART_SendData(USART1, 0x0A);  			
//				while(USART_GetFlagStatus(USART1,USART_FLAG_TXE)==Bit_RESET);	
//			UsartData[38] = 0;
//			UsartData[39] = 0;
////			Stop_Flag = 0;
////			 time_flag = 2 ;
//	// 清除DMA所有标志
//			DMA_Cmd(DMA1_Channel5, DISABLE);	
//			DMA_ClearFlag(DMA1_FLAG_TC5);
//			// 使能DMA
//		  Usart_Dma_Init();
		}
	
//	else if(UsartData[1] == 13)//上位机发送停止运动命令
//	{
//		if(UsartData[2] == 10)
//		{
//			if(UsartData[0] == 115)
//			{
//				
//				for(i=0;i<6;i++)
//				{
//					for(j=0;j<4;j++)
//					{
//						PID[i][j].time_flag = 2;
//						SDPM[i][j] = 0;//将目标霍尔值置零
//						PID[i][j].flag_mode = 0;//将pid运算flag置零
//						PID[i+6][j].flag_mode = 0;//将pid运算flag置零
////						Stop_Flag = 1;
//						
//						PID[i][j].ab_PIDp_output = 0;
//						PID[i+6][j].ab_PIDp_output = 0;
//					}
//				}
//				//返回确认已经置零
//				USART_SendData(USART1, 0x73);  			
//				while(USART_GetFlagStatus(USART1,USART_FLAG_TXE)==Bit_RESET);
//				USART_SendData(USART1, 0x0D);  			
//				while(USART_GetFlagStatus(USART1,USART_FLAG_TXE)==Bit_RESET);
//				USART_SendData(USART1, 0x0A);  			
//				while(USART_GetFlagStatus(USART1,USART_FLAG_TXE)==Bit_RESET);	
//				UsartData[0] = 0;
//				UsartData[1] = 0;
//				UsartData[2] = 0;
//		// 清除DMA所有标志
//				DMA_Cmd(DMA1_Channel5, DISABLE);	
//				DMA_ClearFlag(DMA1_FLAG_TC5);
//				// 使能DMA
//				Usart_Dma_Init();
//			}
//		}
//	}
//}

////字符串发送程序
//void USART_SendString(char *str) {  
//    while (*str) {  
//        while (!(USART1->SR & USART_FLAG_TXE));  
//        USART1->DR = (uint16_t)(*str++);  
//    }  
//    while (!(USART1->SR & USART_FLAG_TC));  
//} 

////数字转化为字符串发送程序
//void USART_SendNumString(float x)
//{
//	char buffer[10];
//	sprintf(buffer, "%.6f", x); 
//	USART_SendString(buffer);
//	USART_SendString("\r\n");
//}

////带符号发送16进制数，专门用来发送AD7606读取的
//void ProcessNumber(uint16_t num) {

//    if (num & 0x8000) {
//        uint16_t negative = ~num + 1; 
//  			char buffer[10];
//        sprintf(buffer, "-%d", negative);
//        USART_SendString(buffer);
//    } else {
//        char buffer[10];
//        sprintf(buffer, "%d", num); 
//        USART_SendString(buffer); 
//    }
//		USART_SendString("\r\n");
//}
