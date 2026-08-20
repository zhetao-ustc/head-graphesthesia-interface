#include "PIDab.h"
ab_PID_struct PID[2*NUMOFSEG][GROUPOFSENSOR];
int time_flag = 1;
//初始PID的设置
float Kp_p[12][4] = {{50, 50, 50, 50},{350, 350, 350, 350},{350, 350, 350, 350},{350, 350, 350, 350},
                     {350, 350, 350, 350},{350, 350, 350, 350},{50, 50, 50, 50},{350, 350, 350, 350},
                     {350, 350, 350, 350},{350, 350, 350, 350},{350, 350, 350, 350},{350, 350, 350, 350}};	

float Ki_p[12][4] = {{1, 1, 1, 1},{1, 1, 1, 1},{1, 1, 1, 1},{1, 1, 1, 1},
                     {1, 1, 1, 1},{1, 1, 1, 1},{1, 1, 1, 1},{1, 1, 1, 1},
                     {1, 1, 1, 1},{1, 1, 1, 1},{1, 1, 1, 1},{1, 1, 1, 1}};		

float Kd_p[12][4] = {{2, 2, 2, 2},{2, 2, 2, 2},{2, 2, 2, 2},{2, 2, 2, 2},
                     {2, 2, 2, 2},{2, 2, 2, 2},{2, 2, 2, 2},{2, 2, 2, 2},
                     {2, 2, 2, 2},{2, 2, 2, 2},{2, 2, 2, 2},{2, 2, 2, 2}};

//float max_HallValue[12][4] = {{790, 801, 765, 806},{805, 800, 778, 795},{805, 804, 780, 795},{805, 801, 770, 795},{720, 796, 770, 809},{725, 797, 805, 800},
//                              {790, 801, 765, 806},{805, 800, 778, 795},{805, 804, 780, 795},{805, 801, 770, 795},{720, 796, 770, 809},{725, 797, 805, 800}};

//float min_HallValue[12][4] = {{500, 615, 535, 630},{500, 590, 520, 590},{500, 562, 525, 534},{500, 556, 545, 530},{585, 556, 619, 548},{590, 785, 500, 650},
//                              {500, 615, 535, 630},{500, 590, 520, 590},{500, 562, 525, 534},{500, 556, 545, 530},{585, 556, 619, 548},{590, 785, 500, 650}};
float max_HallValue[12][4] = {{800, 21000, 800, 800},{805, 800, 778, 795},{805, 804, 780, 795},{805, 801, 770, 795},{720, 796, 770, 809},{725, 797, 805, 800},
                              {800, 21000, 800, 800},{805, 800, 778, 795},{805, 804, 780, 795},{805, 801, 770, 795},{720, 796, 770, 809},{725, 797, 805, 800}};

float min_HallValue[12][4] = {{600, 17000, 600, 600},{500, 590, 520, 590},{500, 562, 525, 534},{500, 556, 545, 530},{585, 556, 619, 548},{590, 785, 500, 650},
                              {600, 17000, 600, 600},{500, 590, 520, 590},{500, 562, 525, 534},{500, 556, 545, 530},{585, 556, 619, 548},{590, 785, 500, 650}};


void ab_PID_init(void)
{
	u8 i,j = 0;
	for(i = 0; i < 2*NUMOFSEG; i++)
	{
		for(j = 0; j < NUMOFSMA; j++)
		{
			PID[i][j].HallValue_Actual = 0;
			PID[i][j].deltaHallValue_Actual = 0;
			
			PID[i][j].HallValue_Set = 0;
			PID[i][j].deltaHallValue_Set = 0;
			
			PID[i][j].Integral_P = 0;
			PID[i][j].Integral_S = 0;			
			PID[i][j].ErrP0 = 0;
			PID[i][j].ErrS0 = 0;
			PID[i][j].ErrP1 = 0;//上次偏差值，用来实现微分调节
			PID[i][j].ErrS1 = 0;

			PID[i][j].ab_PIDp_output = 0;
			PID[i][j].ab_PIDs_output = 0;
			
			PID[i][j].flag_mode = 0;
			PID[i][j].dir_0 = 0;
			PID[i][j].wait_time = 0;
			
			PID[i][j].Kpp = Kp_p[i][j];
			PID[i][j].Kpi = Ki_p[i][j];
			PID[i][j].Kpd = Kd_p[i][j];	
			
			PID[i][j].max_HallValue = max_HallValue[i][j];
			PID[i][j].min_HallValue = min_HallValue[i][j];
			
			
		}
	}
}

void ab_PID_realize(void)
{
	u8 i,j = 0;
  for(i = 0; i < NUMOFSEG; i++)
	{
		for(j = 0; j < GROUPOFSENSOR; j++)
		{	
			PID[i][j].HallValue_Actual = POSMeasure[i][j];//DPM[i][j];					// 测量值输入到PID控制器中
			
			if(((PID[i][j].HallValue_Actual<PID[i][j].max_HallValue)&&(PID[i][j].HallValue_Actual>PID[i][j].min_HallValue))||(mode == 1))							// 测量值是否在被测范围内
			{
				if((PID[i][j].flag_mode == 1 ) )						// PID控制器是否启动：1启动，0终止
				{	
					
					if((u16)(SDPM[i][j]) != 61166)					// 期望值SDPM是否为有效数据（注意数据类型）
					{
//						GPIO_SetBits(GPIOF, P[2]);					// 程序调试用
						PID[i][j].HallValue_Set = SDPM[i][j];		// 期望值SDPM输入到PID控制器中；
						// 收缩位移为正；拉伸位移为负；
						PID[i][j].ErrP0 = -PID[i][j].HallValue_Set + PID[i][j].HallValue_Actual;
	
						if((i<4)&&(j == 0))
						{
							PID[i][j].ab_PIDp_output = 0; //此处的pid为无效pid
						}						
						else
						{
//							PID[i][j].Integral_P += PID[i][j].ErrP0;
							PID[i][j].Differential_P = PID[i][j].ErrP0 - PID[i][j].ErrP1;	
//							PID[i][j].Pid_output = PID[i][j].Kpp * PID[i][j].ErrP0 + PID[i][j].Kpi * PID[i][j].Integral_P + PID[i][j].Kpd * PID[i][j].Differential_P;//正向收缩弹簧PID
							PID[i][j].Pid_output = PID[i][j].Kpp * PID[i][j].ErrP0 + PID[i][j].Kpd * PID[i][j].Differential_P;//正向收缩弹簧PID
							PID[i][j].ErrP1 = PID[i][j].ErrP0;
							if (( PID[i][j].ErrP0 <= 40 )&& ( PID[i][j].ErrP0 >= -40)){
									PID[i][j].Pid_output =  0.5 * PID[i][j].Pid_output;
								}
							if (PID[i][j].Pid_output > 0){
								PID[i][j].ab_PIDp_output = PID[i][j].Pid_output;
								PID[i+NUMOFSEG][j].ab_PIDp_output = 0;
							}
							else {
								PID[i][j].ab_PIDp_output = 0;
								PID[i+NUMOFSEG][j].ab_PIDp_output = - PID[i][j].Pid_output;
							}
							if(PID[i][j].ab_PIDp_output <= -4095)				//设置第1根弹簧的输出下线
								PID[i][j].ab_PIDp_output = -4095;
							else if(PID[i][j].ab_PIDp_output >= 4095)			//设置第1根弹簧的输出上限
								PID[i][j].ab_PIDp_output = 4095;								
							if(PID[i+NUMOFSEG][j].ab_PIDp_output <= -4095)				//设置第2根弹簧的输出下线
								{
									PID[i+NUMOFSEG][j].ab_PIDp_output = -4095;
								}
							else if(PID[i+NUMOFSEG][j].ab_PIDp_output >= 4095)			//设置第2根弹簧的输出上限
							{
								PID[i+NUMOFSEG][j].ab_PIDp_output = 4095;
							}
				  	}  
					}    
				}
        					
			}        
			if((PID[i][j].HallValue_Actual>=PID[i][j].max_HallValue)||(PID[i][j].HallValue_Actual<=PID[i][j].min_HallValue))
			{
				PID[i+NUMOFSEG][j].ab_PIDp_output = 0;
				PID[i+NUMOFSEG][j].flag_mode = 0;
				PID[i][j].ab_PIDp_output = 0;
				PID[i][j].flag_mode = 0;
			}
			
			if (PID[i][j].time_flag == 1)
	{
		if (( PID[i][j].ErrP0 <= 10 )&& ( PID[i][j].ErrP0 >= -10)){
				PID[i][j].time_flag = 2;
			}
		else{
			PID[i][j].ab_PIDp_output = 0;
			PID[i+NUMOFSEG][j].ab_PIDp_output = 0;
			PID[i][j].flag_mode = 0;
			PID[i+NUMOFSEG][j].flag_mode = 0;
		}
	}
					
		}
	}	
	if(SDPM[5][2]==200)
	{
		PID[5][2].ab_PIDp_output=2000;
	}
	if(SDPM[5][2]==100)
	{
		PID[5][2].ab_PIDp_output=-1000;
	}
	realize_pid();//实现pid
}

//void ab_PID_realize(void)
//{
//	u8 i,j = 0;
//  for(i = 0; i < NUMOFSEG; i++)
//	{
//		for(j = 0; j < GROUPOFSENSOR; j++)
//		{
//			
//			PID[i][j].HallValue_Actual = POSMeasure[i][j];//DPM[i][j];					// 测量值输入到PID控制器中
//			
//			if(((PID[i][j].HallValue_Actual<PID[i][j].max_HallValue)&&(PID[i][j].HallValue_Actual>PID[i][j].min_HallValue))||(mode == 1))							// 测量值是否在被测范围内
//			{
//				if(PID[i][j].flag_mode == 1)						// PID控制器是否启动：1启动，0终止
//				{	
//					
//					if((u16)(SDPM[i][j]) != 61166)					// 期望值SDPM是否为有效数据（注意数据类型）
//					{
////						GPIO_SetBits(GPIOF, P[2]);					// 程序调试用
//						PID[i][j].HallValue_Set = SDPM[i][j];		// 期望值SDPM输入到PID控制器中；
//						// 收缩位移为正；拉伸位移为负；
//						PID[i][j].ErrP0 = -PID[i][j].HallValue_Set + PID[i][j].HallValue_Actual;
//						
//						if((i<4)&&(j == 0))
//						{
//							PID[i][j].ab_PIDp_output = 0; //此处的pid为无效pid
//						}						
//						else
//						{
//							if((PID[i][j].ErrP0 > 2)&&(PID[i+NUMOFSEG][j].dir_0 == 0))
//							{
//								PID[i][j].Integral_P += PID[i][j].ErrP0;
//								//PID[i][j].ab_PIDp_output = 4000; 
//								PID[i][j].ab_PIDp_output = PID[i][j].Kpp * PID[i][j].ErrP0 + PID[i][j].Kpi * PID[i][j].Integral_P + PID[i][j].Kpd * (PID[i][j].ErrP0 - PID[i][j].ErrP1);//正向收缩弹簧PID
//								PID[i][j].ErrP1 = PID[i][j].ErrP0;
////								PID[i][j].ab_PIDp_output = 800;//正向收缩弹簧PID

//								if(PID[i][j].ab_PIDp_output <= -4095)				//设置第1根弹簧的输出下线
//									PID[i][j].ab_PIDp_output = -4095;
//								else if(PID[i][j].ab_PIDp_output >= 4095)			//设置第1根弹簧的输出上限
//									PID[i][j].ab_PIDp_output = 4095;	
//							
//								PID[i+NUMOFSEG][j].ab_PIDp_output = 0;
//								PID[i][j].dir_0 = 1;
//							}
//							if((PID[i][j].ErrP0 < -2)&&(PID[i][j].dir_0 == 0))
//							{
//								PID[i+NUMOFSEG][j].ErrP0 = -1 * PID[i][j].ErrP0;
//								PID[i+NUMOFSEG][j].Integral_P += PID[i+NUMOFSEG][j].ErrP0;  //拉伸时反向的SMA弹簧的积分项
//							//拉伸时反向的SMA弹簧的PID
//								//PID[i+NUMOFSEG][j].ab_PIDp_output = 4000;
//								PID[i+NUMOFSEG][j].ab_PIDp_output = PID[i+NUMOFSEG][j].Kpp * PID[i+NUMOFSEG][j].ErrP0 + PID[i+NUMOFSEG][j].Kpi * PID[i+NUMOFSEG][j].Integral_P + PID[i+NUMOFSEG][j].Kpd * (PID[i+NUMOFSEG][j].ErrP0 - PID[i+NUMOFSEG][j].ErrP1);
//                PID[i+NUMOFSEG][j].ErrP1 = PID[i+NUMOFSEG][j].ErrP0;
////								PID[i+NUMOFSEG][j].ab_PIDp_output = 800;
//								if(PID[i+NUMOFSEG][j].ab_PIDp_output <= -4095)				//设置第2根弹簧的输出下线
//								{
//									PID[i+NUMOFSEG][j].ab_PIDp_output = -4095;
//								}
//									else if(PID[i+NUMOFSEG][j].ab_PIDp_output >= 4095)			//设置第2根弹簧的输出上限
//									{
//										PID[i+NUMOFSEG][j].ab_PIDp_output = 4095;
//									}
//								PID[i][j].ab_PIDp_output = 0;
//								PID[i+NUMOFSEG][j].dir_0 = 1;
//							}
//							if((PID[i][j].ErrP0 < 2)&&(PID[i][j].ErrP0 > -2))
//							{
//								PID[i][j].ab_PIDp_output = 0;
//								PID[i][j].flag_mode = 0;
//								PID[i+NUMOFSEG][j].ab_PIDp_output = 0;
//                PID[i+NUMOFSEG][j].flag_mode = 0;
//								PID[i][j].dir_0 = 0;
//								PID[i+NUMOFSEG][j].dir_0 = 0;
//              }
//							
//							if(PID[i][j].dir_0 == 1)
//							{
//								if(PID[i][j].ErrP0 < -2)
//								{
//									PID[i][j].dir_0 = 0;
//									PID[i][j].ab_PIDp_output = 0;
//									PID[i][j].flag_mode =0;
//									mode = 0;
//								}
//							}
//							if(PID[i+NUMOFSEG][j].dir_0 == 1)
//							{
//								if(PID[i][j].ErrP0 > 2)
//								{
//									PID[i+NUMOFSEG][j].dir_0 = 0;
//									PID[i+NUMOFSEG][j].ab_PIDp_output = 0;
//									PID[i][j].flag_mode =0;
//									mode =0;
//								}  
//							}   				
//							
//				  	}  
//					}    
//				}
//        					
//			}        
//			if((PID[i][j].HallValue_Actual>=PID[i][j].max_HallValue)||(PID[i][j].HallValue_Actual<=PID[i][j].min_HallValue))
//			{
//				PID[i+NUMOFSEG][j].ab_PIDp_output = 0;
//				PID[i+NUMOFSEG][j].flag_mode = 0;
//				PID[i][j].ab_PIDp_output = 0;
//				PID[i][j].flag_mode = 0;
//			}
//			
//		}
//	}	
//	if(SDPM[5][2]==200)
//	{
//		PID[5][2].ab_PIDp_output=2000;
//	}
//	if(SDPM[5][2]==100)
//	{
//		PID[5][2].ab_PIDp_output=-1000;
//	}
//	realize_pid();//实现pid
//}

void realize_pid()
{
	setPWM(PCA9685_Addr_1, 0, PID[0][1].ab_PIDp_output); //	大拇指MCP朝内，内收
	setPWM(PCA9685_Addr_1, 1, PID[6][1].ab_PIDp_output); //无名指MCP弯曲
 
//	setPWM(PCA9685_Addr_1, 13, PID[5][1].ab_PIDp_output); //手腕内收，正面手腕左
//   setPWM(PCA9685_Addr_1, 9, PID[2][3].ab_PIDp_output); //中指左
//	setPWM(PCA9685_Addr_1, 7, PID[8][3].ab_PIDp_output); //中指右
//	setPWM(PCA9685_Addr_1, 5, PID[2][1].ab_PIDp_output); //中指PIP弯曲
//	setPWM(PCA9685_Addr_1, 3, PID[8][1].ab_PIDp_output); //中指PIP拉伸
//	
//	setPWM(PCA9685_Addr_1, 14, PID[7][2].ab_PIDp_output); //无名指MCP拉伸	
//    setPWM(PCA9685_Addr_1, 12, PID[1][1].ab_PIDp_output); //无名指PIP弯曲		
//    setPWM(PCA9685_Addr_1, 10, PID[7][1].ab_PIDp_output); //无名指PIP拉伸			
//    setPWM(PCA9685_Addr_1, 8, PID[2][2].ab_PIDp_output); //	中指MCP弯曲	
//    setPWM(PCA9685_Addr_1, 6, PID[8][2].ab_PIDp_output); //	中指MCP拉伸	
//	
//	 setPWM(PCA9685_Addr_1, 4, PID[4][2].ab_PIDp_output); //大拇指MCP弯曲	
//   setPWM(PCA9685_Addr_1, 2, PID[10][2].ab_PIDp_output); //	大拇指MCP拉伸
//   
//	 setPWM(PCA9685_Addr_2, 15, PID[10][3].ab_PIDp_output); //大拇指MCP朝外，外展
//	
//	
//	
//	
//	setPWM(PCA9685_Addr_2, 13, PID[4][1].ab_PIDp_output); //大拇指PIP弯曲
//	setPWM(PCA9685_Addr_2, 11, PID[10][1].ab_PIDp_output); //大拇指PIP拉伸
//	setPWM(PCA9685_Addr_2, 9, PID[4][0].ab_PIDp_output); //大拇指DIP弯曲
//	setPWM(PCA9685_Addr_2, 7, PID[10][0].ab_PIDp_output); //大拇指DIP拉伸
////	setPWM(PCA9685_Addr_2, 5, PID[5][0].ab_PIDp_output); //大拇指CMC顺时针旋转
//  setPWM(PCA9685_Addr_2, 5, PID[11][0].ab_PIDp_output); //大拇指CMC逆时针旋转
//    setPWM(PCA9685_Addr_2, 3, PID[6][3].ab_PIDp_output); //小指外展-朝右
//	setPWM(PCA9685_Addr_2, 1, PID[0][3].ab_PIDp_output); //小指内收-朝左	
//	setPWM(PCA9685_Addr_2, 0, PID[5][3].ab_PIDp_output); //手腕前
//	setPWM(PCA9685_Addr_2, 2, PID[6][1].ab_PIDp_output); //小指PIP拉伸		
//	setPWM(PCA9685_Addr_2, 14, PID[0][1].ab_PIDp_output); //小指PIP弯曲	
//	setPWM(PCA9685_Addr_2, 12, PID[6][2].ab_PIDp_output); //小指MCP拉伸	
//	setPWM(PCA9685_Addr_2, 10, PID[0][2].ab_PIDp_output); //小指MCP弯曲		
//	setPWM(PCA9685_Addr_2, 8, PID[7][3].ab_PIDp_output); //无名指外展-朝右	
//	setPWM(PCA9685_Addr_2, 4, PID[1][3].ab_PIDp_output); //无名指内收-朝左(不行)

////	setPWM(PCA9685_Addr_2, 4, 2000); //无名指内收-朝左(不行)
//	
//	
//	
//    setPWM(PCA9685_Addr_3, 15, PID[5][0].ab_PIDp_output); //大拇指CMC顺时针旋转
//    setPWM(PCA9685_Addr_3, 14, PID[11][1].ab_PIDp_output); //手腕外展，正面手腕右	
//    setPWM(PCA9685_Addr_3, 12, PID[9][3].ab_PIDp_output); //食指内收，右 	
//    setPWM(PCA9685_Addr_3, 10, PID[3][3].ab_PIDp_output); //食指外展，左	
//	setPWM(PCA9685_Addr_3, 8, PID[11][3].ab_PIDp_output); //手腕后
//	setPWM(PCA9685_Addr_3, 6, PID[9][2].ab_PIDp_output); //食指MCP拉伸
//	setPWM(PCA9685_Addr_3, 4, PID[3][2].ab_PIDp_output); //食指MCP弯曲
//	setPWM(PCA9685_Addr_3, 2, PID[9][1].ab_PIDp_output); //食指PIP拉伸
//	setPWM(PCA9685_Addr_3, 0, PID[3][1].ab_PIDp_output); //食指PIP弯曲
//	


//	setPWM(PCA9685_Addr_3, 11, 2600); //风扇
  
}

