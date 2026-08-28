#include  "Sensor.h"
#include  "stdio.h"
#include  "usart.h"
#include  "string.h"
#include   "spi.h"
#include <math.h>
#include "tim.h"

#ifndef M_PI

#define M_PI 3.14159265358979323f

#endif
 
#define hspi  &hspi1
 static uint8_t s_fm_spi_buff[1024];      //收发缓冲区


/* Table of CRC values for low-order byte */
static const unsigned char auchCRCLo[] = 
{
    0x00, 0xC0, 0xC1, 0x01, 0xC3, 0x03, 0x02, 0xC2, 0xC6, 0x06,
    0x07, 0xC7, 0x05, 0xC5, 0xC4, 0x04, 0xCC, 0x0C, 0x0D, 0xCD,
    0x0F, 0xCF, 0xCE, 0x0E, 0x0A, 0xCA, 0xCB, 0x0B, 0xC9, 0x09,
    0x08, 0xC8, 0xD8, 0x18, 0x19, 0xD9, 0x1B, 0xDB, 0xDA, 0x1A,
    0x1E, 0xDE, 0xDF, 0x1F, 0xDD, 0x1D, 0x1C, 0xDC, 0x14, 0xD4,
    0xD5, 0x15, 0xD7, 0x17, 0x16, 0xD6, 0xD2, 0x12, 0x13, 0xD3,
    0x11, 0xD1, 0xD0, 0x10, 0xF0, 0x30, 0x31, 0xF1, 0x33, 0xF3,
    0xF2, 0x32, 0x36, 0xF6, 0xF7, 0x37, 0xF5, 0x35, 0x34, 0xF4,
    0x3C, 0xFC, 0xFD, 0x3D, 0xFF, 0x3F, 0x3E, 0xFE, 0xFA, 0x3A,
    0x3B, 0xFB, 0x39, 0xF9, 0xF8, 0x38, 0x28, 0xE8, 0xE9, 0x29,
    0xEB, 0x2B, 0x2A, 0xEA, 0xEE, 0x2E, 0x2F, 0xEF, 0x2D, 0xED,
    0xEC, 0x2C, 0xE4, 0x24, 0x25, 0xE5, 0x27, 0xE7, 0xE6, 0x26,
    0x22, 0xE2, 0xE3, 0x23, 0xE1, 0x21, 0x20, 0xE0, 0xA0, 0x60,
    0x61, 0xA1, 0x63, 0xA3, 0xA2, 0x62, 0x66, 0xA6, 0xA7, 0x67,
    0xA5, 0x65, 0x64, 0xA4, 0x6C, 0xAC, 0xAD, 0x6D, 0xAF, 0x6F,
    0x6E, 0xAE, 0xAA, 0x6A, 0x6B, 0xAB, 0x69, 0xA9, 0xA8, 0x68,
    0x78, 0xB8, 0xB9, 0x79, 0xBB, 0x7B, 0x7A, 0xBA, 0xBE, 0x7E,
    0x7F, 0xBF, 0x7D, 0xBD, 0xBC, 0x7C, 0xB4, 0x74, 0x75, 0xB5,
    0x77, 0xB7, 0xB6, 0x76, 0x72, 0xB2, 0xB3, 0x73, 0xB1, 0x71,
    0x70, 0xB0, 0x50, 0x90, 0x91, 0x51, 0x93, 0x53, 0x52, 0x92,
    0x96, 0x56, 0x57, 0x97, 0x55, 0x95, 0x94, 0x54, 0x9C, 0x5C,
    0x5D, 0x9D, 0x5F, 0x9F, 0x9E, 0x5E, 0x5A, 0x9A, 0x9B, 0x5B,
    0x99, 0x59, 0x58, 0x98, 0x88, 0x48, 0x49, 0x89, 0x4B, 0x8B,
    0x8A, 0x4A, 0x4E, 0x8E, 0x8F, 0x4F, 0x8D, 0x4D, 0x4C, 0x8C,
    0x44, 0x84, 0x85, 0x45, 0x87, 0x47, 0x46, 0x86, 0x82, 0x42,
    0x43, 0x83, 0x41, 0x81, 0x80, 0x40
} ;


/*******************************************
@brief  微秒延迟函数
@param  us 时间
*******************************************/

void delay_us(uint16_t nus)
{
__HAL_TIM_SET_COUNTER(&htim7, 0);
	__HAL_TIM_ENABLE(DLY_TIM_Handle);
	while (__HAL_TIM_GET_COUNTER(DLY_TIM_Handle) < nus)
	{
	}
	__HAL_TIM_DISABLE(DLY_TIM_Handle);	}
/*******************************************
@brief  crc8 generation function
@param  *puchMsg crc校验的数组（u8类型、单字节）
@param  usDataLen 数组长度
@return crc校验结果（unsigned char）
*******************************************/
 uint8_t crc8_cal(const uint8_t *puchMsg, uint32_t usDataLen)
{
    unsigned char uchCRCLo = 0xFF ; /* low CRC byte initialized */
    unsigned uIndex ; /* will index into CRC lookup*/
    /* table */
    while (usDataLen--) /* pass through message buffer */
    {
        uIndex   = uchCRCLo ^ *puchMsg++ ; /* calculate the CRC */
        uchCRCLo = auchCRCLo[uIndex] ;
    }
    return uchCRCLo;  
}




/*** 
 * @bridf: 读模组数据
 * @param func_code - 功能码
 * @param addr - 起始地址
 * @param len - 读取的字节数
 * @return NULL:失败;
 *         非NULL:有效数据的buffer，其中第一个字节是status,第二个字节开始是有效数据,最后一位是crc校验码，校验的内容包含前五位的功能码、地址、数据长度等信息
 */
 uint8_t *module_ex_read(uint8_t func_code, uint16_t addr, uint16_t len)
{
//    uint16_t total;
    uint8_t *ptr = NULL;

    s_fm_spi_buff[0] = func_code | (1<<7);
    *(uint16_t*)(s_fm_spi_buff + 1) = addr;
    *(uint16_t*)(s_fm_spi_buff + 3) = len;

    if(len > (sizeof(s_fm_spi_buff) - 10))
    {
        return NULL;
    }

    HAL_GPIO_WritePin(GPIOD,GPIO_PIN_2,GPIO_PIN_RESET);
		delay_us(300);
    HAL_SPI_Transmit(hspi, s_fm_spi_buff, FIN_PCL_NORMAL_HEAD_LEN,HAL_MAX_DELAY);
		delay_us(300);
    HAL_SPI_Receive(hspi, s_fm_spi_buff+FIN_PCL_NORMAL_HEAD_LEN, len + 2,HAL_MAX_DELAY);

		delay_us(100);
    HAL_GPIO_WritePin(GPIOD,GPIO_PIN_2,GPIO_PIN_SET);

//    total = FIN_PCL_NORMAL_HEAD_LEN + 1 + len + 1;
//    if(crc8_cal(s_fm_spi_buff, total))
//    {
////        printf("crc fail \r\n");
//    }
//    else
//    {
        ptr = s_fm_spi_buff + FIN_PCL_NORMAL_HEAD_LEN;
//			        printf("crc sc \r\n");

//    }

    return ptr;

}

 uint8_t *module_ex_read_5(uint8_t func_code, uint16_t addr, uint16_t len,uint8_t num)
{
//    uint16_t total;
    uint8_t *ptr = NULL;

    s_fm_spi_buff[0] = func_code | (1<<7);
    *(uint16_t*)(s_fm_spi_buff + 1) = addr;
    *(uint16_t*)(s_fm_spi_buff + 3) = len;

    if(len > (sizeof(s_fm_spi_buff) - 10))
    {
        return NULL;
    }
		if(num == 1){
    HAL_GPIO_WritePin(GPIOB,GPIO_PIN_7,GPIO_PIN_RESET);
		delay_us(300);
			HAL_SPI_Transmit(hspi, s_fm_spi_buff, FIN_PCL_NORMAL_HEAD_LEN,HAL_MAX_DELAY);
		delay_us(300);
    HAL_SPI_Receive(hspi, s_fm_spi_buff+FIN_PCL_NORMAL_HEAD_LEN, len + 2,HAL_MAX_DELAY);

		HAL_Delay(1);
    HAL_GPIO_WritePin(GPIOB,GPIO_PIN_7,GPIO_PIN_SET);}

		else if(num == 2){
    HAL_GPIO_WritePin(GPIOB,GPIO_PIN_6,GPIO_PIN_RESET);
		delay_us(300);
			HAL_SPI_Transmit(hspi, s_fm_spi_buff, FIN_PCL_NORMAL_HEAD_LEN,HAL_MAX_DELAY);
		delay_us(300);
    HAL_SPI_Receive(hspi, s_fm_spi_buff+FIN_PCL_NORMAL_HEAD_LEN, len + 2,HAL_MAX_DELAY);

		delay_us(300);
    HAL_GPIO_WritePin(GPIOB,GPIO_PIN_6,GPIO_PIN_SET);}

		else if(num == 3){
    HAL_GPIO_WritePin(GPIOD,GPIO_PIN_2,GPIO_PIN_RESET);
		delay_us(300);
			HAL_SPI_Transmit(hspi, s_fm_spi_buff, FIN_PCL_NORMAL_HEAD_LEN,HAL_MAX_DELAY);
		delay_us(300);
    HAL_SPI_Receive(hspi, s_fm_spi_buff+FIN_PCL_NORMAL_HEAD_LEN, len + 2,HAL_MAX_DELAY);

		delay_us(300);
    HAL_GPIO_WritePin(GPIOD,GPIO_PIN_2,GPIO_PIN_SET);}
		else if(num == 4){
    HAL_GPIO_WritePin(GPIOD,GPIO_PIN_1,GPIO_PIN_RESET);
		delay_us(300);
    HAL_SPI_Transmit(hspi, s_fm_spi_buff, FIN_PCL_NORMAL_HEAD_LEN,HAL_MAX_DELAY);
		delay_us(300);
    HAL_SPI_Receive(hspi, s_fm_spi_buff+FIN_PCL_NORMAL_HEAD_LEN, len + 2,HAL_MAX_DELAY);

		HAL_Delay(1);
    HAL_GPIO_WritePin(GPIOD,GPIO_PIN_1,GPIO_PIN_SET);}
		else if(num == 5){
    HAL_GPIO_WritePin(GPIOD,GPIO_PIN_0,GPIO_PIN_RESET);
		delay_us(300);
    HAL_SPI_Transmit(hspi, s_fm_spi_buff, FIN_PCL_NORMAL_HEAD_LEN,HAL_MAX_DELAY);
		delay_us(300);
    HAL_SPI_Receive(hspi, s_fm_spi_buff+FIN_PCL_NORMAL_HEAD_LEN, len + 2,HAL_MAX_DELAY);

		HAL_Delay(1);
    HAL_GPIO_WritePin(GPIOD,GPIO_PIN_0,GPIO_PIN_SET);}
		
		else{ptr = NULL;}

        ptr = s_fm_spi_buff + FIN_PCL_NORMAL_HEAD_LEN;
//			        printf("crc sc \r\n");


    return ptr;

}



/*** 
 * @bridf: 传感器标定
 * @return 
 */
void sensor_calibration(void)
{
    uint8_t func_code = 0x79,addr = 0x03,len = 0x01,data = 0x01,crc = 0;
		uint8_t sc_buff[7];


    sc_buff[0] = func_code & (~(1<<7));
    *(uint16_t*)(sc_buff + 1) = addr;
    *(uint16_t*)(sc_buff + 3) = len; 
		sc_buff[5] = data;


    crc = crc8_cal(s_fm_spi_buff, 6);
    s_fm_spi_buff[6] = crc;//最后一位是crc校验位

    HAL_GPIO_WritePin(GPIOB,GPIO_PIN_7,GPIO_PIN_RESET);
		delay_us(100);
    HAL_SPI_Transmit(&hspi1, sc_buff, 7, HAL_MAX_DELAY);
		delay_us(100);
    HAL_GPIO_WritePin(GPIOB,GPIO_PIN_7,GPIO_PIN_SET);

    HAL_GPIO_WritePin(GPIOB,GPIO_PIN_7,GPIO_PIN_RESET);
		delay_us(100);
    HAL_SPI_Transmit(&hspi1, sc_buff, 7, HAL_MAX_DELAY);
		delay_us(100);
    HAL_GPIO_WritePin(GPIOB,GPIO_PIN_7,GPIO_PIN_SET);

    HAL_GPIO_WritePin(GPIOD,GPIO_PIN_0,GPIO_PIN_RESET);
		delay_us(100);
    HAL_SPI_Transmit(&hspi1, sc_buff, 7, HAL_MAX_DELAY);
		delay_us(100);
    HAL_GPIO_WritePin(GPIOD,GPIO_PIN_0,GPIO_PIN_SET);

    HAL_GPIO_WritePin(GPIOD,GPIO_PIN_1,GPIO_PIN_RESET);
		delay_us(100);
    HAL_SPI_Transmit(&hspi1, sc_buff, 7, HAL_MAX_DELAY);
		delay_us(100);
    HAL_GPIO_WritePin(GPIOD,GPIO_PIN_1,GPIO_PIN_SET);

    HAL_GPIO_WritePin(GPIOD,GPIO_PIN_2,GPIO_PIN_RESET);
		delay_us(100);
    HAL_SPI_Transmit(&hspi1, sc_buff, 7, HAL_MAX_DELAY);
		delay_us(100);
    HAL_GPIO_WritePin(GPIOD,GPIO_PIN_2,GPIO_PIN_SET);
}


/*** 
 * @bridf: 参考代码
 */
void module_ex_test(void)
{

		uint8_t*pdata;
	uint8_t i;
		pdata[0] = 1,pdata[1] = 2;
    //重标定，根据需要执行
//    temp = 1;
//    module_ex_write(0x79, 3, 1, &temp);
//		HAL_Delay(500);

    //读取一部分虚拟网格区域的力值
	for( i = 1;i<5;i++){

    pdata = module_ex_read_5(0x7b, 1010, 1,i);
    if(pdata)
    {
        //pdata[0]是返回的状态，pdata[1]~pdata[27]就是读到的一部分虚拟网格区域的力值
//        printf("read sucess\r\n");
//				if(pdata[1] >= 127)
//				{
//					pdata[1] = pdata[1] - 256;
//				}		
//				if(pdata[2] >=127)
//				{
//					pdata[2] = pdata[2] - 256;
//				}					
//				
//				printf("Fx = %d,Fy = %d,Fz = %d",pdata[1],pdata[2],pdata[3]);
    }
    else
    {
       // printf("read error\r\n");
    }
		printf(" %d, %d",pdata[0],pdata[1]);}
	
		
		printf("\r\n");
}
/*** 
 * @bridf: 读取传感器xyz方向上的合力
 * @param 
 * @return 合力值（带符号）
 */
 float *get_force(uint8_t num)
{

		 uint8_t *pdata;
		static float   force[4];
		pdata = module_ex_read_5(0x7b, 1008, 3,num);
//		float   force_all = 0;
//		int16_t force_x = 0;
//		int16_t force_y = 0;
//		int16_t force_z = 0;

		
	if(pdata[0] == 1){
			if(pdata[1] <=125)
			{
				force[0] = (float)pdata[1];
			}
			else
			{
				force[0] = (float)pdata[1] - 256;
			}
			if(pdata[2] <=125)
			{
				force[1] = (float)pdata[2];
			}
			else
			{
				force[1] = (float)pdata[2] - 256;
			}

			force[2] = (float)pdata[3];
			force[3] = sqrt(force[0] * force[0] + force[1] * force[1] +force[2] * force[2]);
//			return force;
//			printf("%d  %d  %d  \n",pdata[1],pdata[2],pdata[3]);
//		  printf("%.1f  %.1f  %.1f  \n",force[0],force[1],force[2]);


	}
	
			else{force[0] = force[1]= force[2]= force[3] = 300.0f;}//如果读取错误就返回300
			
			return force;
}


/*返回值是一个数组，格式为
FF
0  0  0  0  （12*6）
0  0  0  0  
FE
每个数字所占用的大小都是3（即0  ;12 ;123）；每一行末尾都有\n  
每个数值为对应位置的Z轴力(可以改）大小，输出后应该逆时针旋转90°才得到竖直放置的传感器所对应的坐标（传感器内部的问题，在这里对矩阵操作比较复杂，相信后人的智慧）
*/
void all_get_force_z(void)
{

		uint8_t *pdata;
		pdata = module_ex_read(0x7b, 1038, 216);	   // 计算新数组的大小


//	   if(pdata[0] != 1) return;  // 检查发送标志位
    
    uint8_t extracted_data[72];
    uint16_t data_index = 0;
    
    // 抽取有效数据 (3,6,9...216)（for循环第一项i =1,2,3，分别对应x，y，z方向的力）
    for(uint16_t i = 3; i <= 216; i += 3) {
        extracted_data[data_index++] = pdata[i];
    }
    
    // 构建发送缓冲区
    char tx_buf[350];
    uint16_t buf_pos = 0;
    
    // 帧头
    buf_pos += sprintf(tx_buf + buf_pos, "FF\n");
    
    // 6行数据
    for(uint8_t row = 0; row < 6; row++) {
        for(uint8_t col = 0; col < 12; col++) {
            uint8_t val = extracted_data[row*12 + col];
            
            // 数字转换 为了使输出格式固定，都是占据3个字符，方便处理
            if(val >= 100) {
                tx_buf[buf_pos++] = '0' + val/100;
                tx_buf[buf_pos++] = '0' + (val%100)/10;
                tx_buf[buf_pos++] = '0' + val%10;
            } 
            else if(val >= 10) {
                tx_buf[buf_pos++] = ' ';
                tx_buf[buf_pos++] = '0' + val/10;
                tx_buf[buf_pos++] = '0' + val%10;
            }
            else {
                tx_buf[buf_pos++] = ' ';
                tx_buf[buf_pos++] = ' ';
                tx_buf[buf_pos++] = '0' + val;
            }
            
            // 添加空格（最后一列换行）
            tx_buf[buf_pos++] = (col == 11) ? '\n' : ' ';
        }
    }
    
    // 帧尾
    buf_pos += sprintf(tx_buf + buf_pos, "FE\n");
    
    // 分段发送（防止HAL_MAX_DELAY阻塞）（已用DMA代替）
//    uint16_t sent = 0;
//    while(sent < buf_pos) {
//        uint16_t chunk = (buf_pos - sent) > 64 ? 64 : (buf_pos - sent);
//        HAL_UART_Transmit(&huart1, (uint8_t*)tx_buf + sent, chunk,HAL_MAX_DELAY);//这里用DMA会导致发送不全（已解决）
			  HAL_UART_Transmit(&huart1, (uint8_t*)tx_buf,294,HAL_MAX_DELAY);//这里用DMA会导致发送不全（已解决）
			 // HAL_UART_Transmit_DMA(&huart1, (uint8_t*)tx_buf,150);
				//HAL_UART_Transmit_DMA(&huart1, (uint8_t*)tx_buf + 150,144);
//        sent += chunk;
//    }
			
}

float *get_force1(void)
{

		uint8_t *pdata;
		static float   force1[5];
		pdata = module_ex_read_5(0x7b, 1008, 3,1);
//		float   force_all = 0;
//		int16_t force_x = 0;
//		int16_t force_y = 0;
//		int16_t force_z = 0;

		
	if(pdata[0] != 0){
			if(pdata[1] <=125)
			{
				force1[0] = (float)pdata[1];
			}
			else
			{
				force1[0] = (float)pdata[1] - 256;
			}
			if(pdata[2] <=125)
			{
				force1[1] = (float)pdata[2];
			}
			else
			{
				force1[1] = (float)pdata[2] - 256;
			}

			force1[2] = (float)pdata[3];
			force1[3] = sqrt(force1[0] * force1[0] + force1[1] * force1[1] +force1[2] * force1[2]);
			force1[4] = sqrt(force1[0] * force1[0] + force1[1] * force1[1]);

	}
	
			else{force1[0] = force1[1]= force1[2]= force1[3] = 300.0f;}//如果读取错误就返回300
			
			return force1;
}

float *get_force2(void)
{

		uint8_t *pdata;
		static float   force2[4];
		pdata = module_ex_read_5(0x7b, 1008, 3,2);
//		float   force_all = 0;
//		int16_t force_x = 0;
//		int16_t force_y = 0;
//		int16_t force_z = 0;

		
	if(pdata[0] != 0){
			if(pdata[1] <=125)
			{
				force2[0] = (float)pdata[1];
			}
			else
			{
				force2[0] = (float)pdata[1] - 256;
			}
			if(pdata[2] <=125)
			{
				force2[1] = (float)pdata[2];
			}
			else
			{
				force2[1] = (float)pdata[2] - 256;
			}

			force2[2] = (float)pdata[3];
			force2[3] = sqrt(force2[0] * force2[0] + force2[1] * force2[1] +force2[2] * force2[2]);


	}
	
			else{force2[0] = force2[1]= force2[2]= force2[3] = 300.0f;}//如果读取错误就返回300
			
			return force2;
}

float *get_force3(void)
{

		uint8_t *pdata;
		static float   force3[4];
		pdata = module_ex_read_5(0x7b, 1008, 3,3);
//		float   force_all = 0;
//		int16_t force_x = 0;
//		int16_t force_y = 0;
//		int16_t force_z = 0;

		
	if(pdata[0] != 0){
			if(pdata[1] <=125)
			{
				force3[0] = (float)pdata[1];
			}
			else
			{
				force3[0] = (float)pdata[1] - 256;
			}
			if(pdata[2] <=125)
			{
				force3[1] = (float)pdata[2];
			}
			else
			{
				force3[1] = (float)pdata[2] - 256;
			}

			force3[2] = (float)pdata[3];
			force3[3] = sqrt(force3[0] * force3[0] + force3[1] * force3[1] +force3[2] * force3[2]);

	}
	
			else{force3[0] = force3[1]= force3[2]= force3[3] = 300.0f;}//如果读取错误就返回300
			
			return force3;
}

float *get_force4(void)
{

		uint8_t *pdata;
		static float   force4[4];
		pdata = module_ex_read_5(0x7b, 1008, 3,4);
//		float   force_all = 0;
//		int16_t force_x = 0;
//		int16_t force_y = 0;
//		int16_t force_z = 0;

		
	if(pdata[0] != 0){
			if(pdata[1] <=125)
			{
				force4[0] = (float)pdata[1];
			}
			else
			{
				force4[0] = (float)pdata[1] - 256;
			}
			if(pdata[2] <=125)
			{
				force4[1] = (float)pdata[2];
			}
			else
			{
				force4[1] = (float)pdata[2] - 256;
			}

			force4[2] = (float)pdata[3];
			force4[3] = sqrt(force4[0] * force4[0] + force4[1] * force4[1] +force4[2] * force4[2]);


	}
	
			else{force4[0] = force4[1]= force4[2]= force4[3] = 300.0f;}//如果读取错误就返回300
			
			return force4;
}

float *get_force5(void)
{

		uint8_t *pdata;
		static float   force5[4];
		pdata = module_ex_read_5(0x7b, 1008, 3,5);
//		float   force_all = 0;
//		int16_t force_x = 0;
//		int16_t force_y = 0;
//		int16_t force_z = 0;

		
	if(pdata[0] != 0){
			if(pdata[1] <=125)
			{
				force5[0] = (float)pdata[1];
			}
			else
			{
				force5[0] = (float)pdata[1] - 256;
			}
			if(pdata[2] <=125)
			{
				force5[1] = (float)pdata[2];
			}
			else
			{
				force5[1] = (float)pdata[2] - 256;
			}

			force5[2] = (float)pdata[3];
			force5[3] = sqrt(force5[0] * force5[0] + force5[1] * force5[1] +force5[2] * force5[2]);

	}
	
			else{force5[0] = force5[1]= force5[2]= force5[3] = 300.0f;}//如果读取错误就返回300
			
			return force5;
}

