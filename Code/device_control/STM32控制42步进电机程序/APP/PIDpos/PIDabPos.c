#include "PIDabPos.h"
ab_PID_P_struct PIDp[NumOfSeg][NumOfSMA];
float Kp_p[3] = {7, 10, 7.5};
float Ki_p[3] = {0.12, 0.1, 0.03};
float Kd_p[3] = {0, 0, 0};

void ab_PID_init(void)
{
	u8 i,j = 0;
	for(i = 0; i < NumOfSeg; i++)
	{
		for(j = 0; j < NumOfSMA; j++)
		{
			PIDp[i][j].HallValue_Actual = 0;
			PIDp[i][j].HallValue_Set = 0;
			PIDp[i][j].Err0 = 0;
			PIDp[i][j].Err1 = 0;
			PIDp[i][j].Integral = 0;
			PIDp[i][j].ab_PIDp_output = 0;
			PIDp[i][j].Kp = Kp_p[j];
			PIDp[i][j].Ki = Ki_p[j];
			PIDp[i][j].Kd = Kd_p[j];			
		}
	}
}


void ab_PID_realize(void)
{
	u8 i,j = 0;
	for(i = 0; i < NumOfSeg; i++)
	{
		for(j = 0; j < NumOfSMA; j++)
		{
			//读取实时位置数据
			PIDp[i][j].HallValue_Actual = AdcDataSum[i][j]/N;						
			
			if(Received_data[0] - 11 == j || Received_data[0] - 11 == 3)	//进入第i节，第j根SMA弹簧的控制
			{
				PIDp[i][j].HallValue_Set = Received_data[NumOfSMA*i+j+1];		//读取位置设定值				
				PIDp[i][j].Err0 = PIDp[i][j].HallValue_Set - PIDp[i][j].HallValue_Actual;		//计算设定位置与实际位置之间的误差
				PIDp[i][j].Integral += PIDp[i][j].Err0;			//误差的累加项
				
				PIDp[i][j].Kp = -Kp_p[j];						//第j根弹簧PID参数符号调整
				PIDp[i][j].Ki = -Ki_p[j];
				PIDp[i][j].Kd = -Kd_p[j];
				
				PIDp[i][0].ab_PIDp_output = PIDp[i][0].Kp * PIDp[i][j].Err0 + PIDp[i][0].Ki * PIDp[i][j].Integral + PIDp[i][0].Kd * (PIDp[i][j].Err0 - PIDp[i][j].Err1);		//第i节第1根SMA的加热PWM输出
				PIDp[i][1].ab_PIDp_output = PIDp[i][1].Kp * PIDp[i][j].Err0 + PIDp[i][1].Ki * PIDp[i][j].Integral + PIDp[i][1].Kd * (PIDp[i][j].Err0 - PIDp[i][j].Err1);		//第i节第2根SMA的加热PWM输出
				PIDp[i][2].ab_PIDp_output = PIDp[i][2].Kp * PIDp[i][j].Err0 + PIDp[i][2].Ki * PIDp[i][j].Integral + PIDp[i][2].Kd * (PIDp[i][j].Err0 - PIDp[i][j].Err1);		//第i节第3根SMA的加热PWM输出					
				PIDp[i][j].Err1 = PIDp[i][j].Err0;
				
				PIDp[i][j].Kp = Kp_p[j];						//第j根弹簧PID参数复原
				PIDp[i][j].Ki = Ki_p[j];
				PIDp[i][j].Kd = Kd_p[j];
				
				if(PIDp[i][0].ab_PIDp_output <= 0)				//设置第1根弹簧的输出下线
				PIDp[i][0].ab_PIDp_output = 0;
				else if(PIDp[i][0].ab_PIDp_output >= 4095)		//设置第1根弹簧的输出上限
				PIDp[i][0].ab_PIDp_output = 4095;

				if(PIDp[i][1].ab_PIDp_output <= 0)				//设置第2根弹簧的输出下线
				PIDp[i][1].ab_PIDp_output = 0;
				else if(PIDp[i][1].ab_PIDp_output >= 4095)		//设置第2根弹簧的输出上限
				PIDp[i][1].ab_PIDp_output = 4095;	

				if(PIDp[i][2].ab_PIDp_output <= 0)				//设置第3根弹簧的输出下线
				PIDp[i][2].ab_PIDp_output = 0;
				else if(PIDp[i][2].ab_PIDp_output >= 4095)		//设置第3根弹簧的输出上限
				PIDp[i][2].ab_PIDp_output = 4095;	

				setPWM(PCA9685_Addr_1, 3*i, PIDp[i][0].ab_PIDp_output);
				setPWM(PCA9685_Addr_1, 3*i+1, PIDp[i][1].ab_PIDp_output);
				setPWM(PCA9685_Addr_1, 3*i+2, PIDp[i][2].ab_PIDp_output);				
			}
			else if(Received_data[0] == 0)
			{
				setPWM(PCA9685_Addr_1, 3*i, 0);
				setPWM(PCA9685_Addr_1, 3*i+1, 0);
				setPWM(PCA9685_Addr_1, 3*i+2, 0);
				PIDp[i][0].ab_PIDp_output = 0;
				PIDp[i][1].ab_PIDp_output = 0;
				PIDp[i][2].ab_PIDp_output = 0;
				PIDp[i][j].Integral = 0;
			}
		}
	}	
}

